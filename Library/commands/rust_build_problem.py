#!/usr/bin/env python3
import os
import json
import re
import shutil
import subprocess
import sys
import argparse
import toml

def resolve_or_register_bin(global_project_root, problem_execution_dir):
    """
    カレントディレクトリの main.rs に対応する Cargo の bin 名を特定する。
    Cargo.toml に未登録の場合は自動的に追加する。
    """
    main_rs_path = os.path.join(problem_execution_dir, "main.rs")
    if not os.path.exists(main_rs_path):
        print(f"ERROR: '{main_rs_path}' が見つかりません。", file=sys.stderr)
        sys.exit(1)

    rel_main_rs_path = os.path.relpath(main_rs_path, global_project_root).replace(os.sep, '/')
    cargo_toml_path = os.path.join(global_project_root, "Cargo.toml")

    if not os.path.exists(cargo_toml_path):
        print(f"ERROR: '{cargo_toml_path}' が見つかりません。", file=sys.stderr)
        sys.exit(1)

    try:
        with open(cargo_toml_path, 'r', encoding='utf-8') as f:
            cargo_data = toml.load(f)
    except Exception as e:
        print(f"ERROR: {cargo_toml_path} の読み込みに失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    if 'bin' not in cargo_data:
        cargo_data['bin'] = []
    elif not isinstance(cargo_data['bin'], list):
        print(f"ERROR: {cargo_toml_path} の 'bin' が配列ではありません。", file=sys.stderr)
        sys.exit(1)

    # 1. Cargo.toml 内に同じ path のエントリが既にあるか検索
    for entry in cargo_data['bin']:
        if isinstance(entry, dict) and entry.get('path') == rel_main_rs_path:
            bin_name = entry.get('name')
            if bin_name:
                return bin_name

    # 2. 未登録の場合、contest.acc.json があればそこから task_id を取得試行
    problem_label = os.path.basename(problem_execution_dir)
    parent_dir = os.path.dirname(problem_execution_dir)
    contest_json_path = os.path.join(parent_dir, "contest.acc.json")
    candidate_name = None

    if os.path.exists(contest_json_path):
        try:
            with open(contest_json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for task in data.get("tasks", []):
                if isinstance(task.get("directory"), dict) and task["directory"].get("path") == problem_label:
                    candidate_name = task.get("id")
                    break
        except Exception:
            pass

    # 3. contest.acc.json から取得できなかった場合はディレクトリ名・相対パスから生成
    existing_names = {entry.get('name') for entry in cargo_data['bin'] if isinstance(entry, dict)}
    if not candidate_name:
        dir_name = re.sub(r'[^a-zA-Z0-9_-]', '_', problem_label)
        if dir_name and dir_name not in existing_names:
            candidate_name = dir_name
        else:
            rel_dir = os.path.relpath(problem_execution_dir, global_project_root).replace(os.sep, '_')
            candidate_name = re.sub(r'[^a-zA-Z0-9_-]', '_', rel_dir)

    # 既存エントリに同名がある場合は path を更新、なければ新規追加
    updated = False
    for entry in cargo_data['bin']:
        if isinstance(entry, dict) and entry.get('name') == candidate_name:
            print(f"INFO: Cargo.toml のバイナリ '{candidate_name}' のパスを更新します ({entry.get('path')} -> {rel_main_rs_path})。")
            entry['path'] = rel_main_rs_path
            updated = True
            break

    if not updated:
        print(f"INFO: Cargo.toml にバイナリ '{candidate_name}' (path: '{rel_main_rs_path}') を自動登録します。")
        cargo_data['bin'].append({
            "name": candidate_name,
            "path": rel_main_rs_path
        })

    try:
        with open(cargo_toml_path, 'w', encoding='utf-8') as f:
            toml.dump(cargo_data, f)
    except Exception as e:
        print(f"ERROR: {cargo_toml_path} の更新に失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    return candidate_name

def main():
    parser = argparse.ArgumentParser(description="Build Rust problem and move binary")
    parser.add_argument(
        "--no-overflow-panic", "-n",
        action="store_true",
        help="Compile without panicking on integer/usize overflow"
    )
    args, unknown = parser.parse_known_args()

    # スクリプト自身の絶対パスから 'procon' ディレクトリを特定
    script_full_path = os.path.abspath(__file__)
    script_dir = os.path.dirname(script_full_path)
    library_dir = os.path.dirname(script_dir)
    global_project_root = os.path.dirname(library_dir)
    # print(f"INFO: グローバルプロジェクトルート (procon ディレクトリ): {global_project_root}") # デバッグ用

    # 1. スクリプトが実行されたカレントワーキングディレクトリ（問題のディレクトリ）を取得
    problem_execution_dir = os.getcwd()
    # print(f"INFO: スクリプト実行ディレクトリ: {problem_execution_dir}") # デバッグ用

    # 2. Cargoバイナリ名を特定（未登録なら Cargo.toml に自動登録）
    cargo_bin_name = resolve_or_register_bin(global_project_root, problem_execution_dir)
    print(f"INFO: 対象のCargoバイナリ名: {cargo_bin_name}")

    # 3. cargo build コマンドを構築して実行
    # Cargoに常に色付き出力を強制する
    build_command = ["cargo", "build", "--bin", cargo_bin_name, "--color", "always"]

    # オプションでusizeオーバーフローによるパニックを防止する場合、RUSTFLAGS環境変数を設定する
    env = os.environ.copy()
    if args.no_overflow_panic:
        existing_rustflags = env.get("RUSTFLAGS", "")
        if existing_rustflags:
            env["RUSTFLAGS"] = f"{existing_rustflags} -C overflow-checks=off"
        else:
            env["RUSTFLAGS"] = "-C overflow-checks=off"
        print("INFO: usizeのオーバーフローでパニックしないようにコンパイルします。")
        print(f"INFO: コマンド実行: RUSTFLAGS=\"{env['RUSTFLAGS']}\" `{' '.join(build_command)}` (in directory: `{global_project_root}`)")
    else:
        print(f"INFO: コマンド実行: `{' '.join(build_command)}` (in directory: `{global_project_root}`)")

    try:
        # check=False にして、エラー時もプロセス情報を取得できるようにする
        # text=False (デフォルト) のままにして、stdout/stderr をバイト列で受け取る
        process = subprocess.run(
            build_command,
            cwd=global_project_root, # ビルドコンテキストは Cargo.toml があるルートディレクトリ
            env=env,                # 環境変数を渡す
            capture_output=True,    # stdout と stderr をキャプチャ
            check=False             # 終了コードが0でなくても例外を発生させない
        )

        # Cargoの標準出力を表示 (色情報保持のためバイト列のまま)
        if process.stdout:
            sys.stdout.buffer.write(process.stdout)
            sys.stdout.flush() # バッファをフラッシュして即時表示

        # Cargoの標準エラー出力を表示 (色情報保持のためバイト列のまま)
        if process.stderr:
            sys.stderr.buffer.write(process.stderr)
            sys.stderr.flush() # バッファをフラッシュして即時表示

        # ビルド失敗の判定
        if process.returncode != 0:
            # Cargo自身がエラーメッセージを色付きで stderr に出力しているはずなので、
            # ここでは追加のエラーメッセージのみ表示
            print(f"ERROR: Cargo build が失敗しました (終了コード {process.returncode})。", file=sys.stderr)
            sys.exit(1)
        
        print("INFO: Cargo build 成功。")
            
    except FileNotFoundError:
        print("ERROR: 'cargo' コマンドが見つかりません。Rustがインストールされ、PATHに含まれているか確認してください。", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        # subprocess.run 自体の予期せぬエラー
        print(f"ERROR: Cargo build 実行中に予期せぬエラーが発生しました: {e}", file=sys.stderr)
        sys.exit(1)

    # 8. コンパイルされた実行ファイルのパスを特定 (procon/target/debug/ を参照)
    # 元の実行ファイル名は cargo_bin_name (Windowsでは .exe付き)
    source_executable_filename_original = cargo_bin_name
    if sys.platform == "win32":
        source_executable_filename_original += ".exe"
    
    source_executable_path = os.path.join(global_project_root, "target", "debug", source_executable_filename_original)
    # print(f"INFO: 生成された実行ファイルのパス (想定): {source_executable_path}") # デバッグ用

    if not os.path.exists(source_executable_path):
        release_executable_path = os.path.join(global_project_root, "target", "release", source_executable_filename_original)
        if os.path.exists(release_executable_path):
            print(f"WARNING: 実行ファイルがデバッグパスに見つかりませんでしたが、リリースパスに存在しました: {release_executable_path}", file=sys.stderr)
            print("WARNING: このスクリプトは主にデバッグビルドを想定しています。--release でビルドした場合、パスが異なります。", file=sys.stderr)
            print(f"ERROR: 実行ファイルが想定されたデバッグパスに見つかりません: {source_executable_path}", file=sys.stderr) # デバッグパスを優先
        else:
            print(f"ERROR: 実行ファイルが {source_executable_path} に見つかりません (リリースパスにも見つかりませんでした)。", file=sys.stderr)
        sys.exit(1)
        
    # 9. 実行ファイルの移動先パスとファイル名を構築
    # 移動後のファイル名を "a.out" (Windowsでは "a.out.exe") にする
    destination_filename = "a.out"
    if sys.platform == "win32":
        destination_filename += ".exe"
    destination_executable_path = os.path.join(problem_execution_dir, destination_filename)
    print(f"INFO: 実行ファイルの移動先パス: {destination_executable_path}")

    # 10. 実行ファイルを移動
    try:
        shutil.move(source_executable_path, destination_executable_path)
        print(f"SUCCESS: 実行ファイルを {destination_executable_path} に正常に移動しました。")
    except Exception as e:
        print(f"ERROR: 実行ファイルの移動に失敗しました ({source_executable_path} -> {destination_executable_path}): {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
