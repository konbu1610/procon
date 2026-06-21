#!/usr/bin/env python3
import os
import json
import shutil
import subprocess
import sys
import argparse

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

    # 2. 問題ラベル（ディレクトリ名から取得、例: "a"）
    problem_label = os.path.basename(problem_execution_dir)
    if not problem_label:
        print("ERROR: 現在のディレクトリパスから問題ラベルを特定できませんでした。", file=sys.stderr)
        sys.exit(1)
    # print(f"INFO: 問題ラベル: {problem_label}") # デバッグ用

    # 3. Cargoプロジェクトのルートディレクトリを特定（問題ディレクトリの親ディレクトリ）
    cargo_project_root = os.path.dirname(problem_execution_dir)
    # print(f"INFO: Cargoプロジェクトルート (ビルド実行場所): {cargo_project_root}") # デバッグ用

    # 4. contest.acc.json のパスを構築
    contest_json_path = os.path.join(cargo_project_root, "contest.acc.json")
    # print(f"INFO: contest.acc.json のパス: {contest_json_path}") # デバッグ用

    if not os.path.exists(contest_json_path):
        print(f"ERROR: 設定ファイル '{contest_json_path}' が見つかりません。", file=sys.stderr)
        sys.exit(1)

    # 5. contest.acc.json を読み込み、contest.id を抽出
    try:
        with open(contest_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        contest_info = data.get("contest")
        if not contest_info:
            print(f"ERROR: '{contest_json_path}' 内に 'contest' オブジェクトが見つかりません。", file=sys.stderr)
            sys.exit(1)
            
        contest_id = contest_info.get("id")
        task_id = None
        tasks = data.get("tasks")
        for task in tasks:
            if task.get("directory").get("path") == problem_label:
                task_id = task.get("id")
                break

        if (not contest_id) or (not task_id):
            print(f"ERROR: '{contest_json_path}' 内に 'contest.id' が見つかりません。", file=sys.stderr)
            sys.exit(1)
        # print(f"INFO: コンテストID: {contest_id}") # デバッグ用
    except json.JSONDecodeError:
        print(f"ERROR: {contest_json_path} のJSONデコードに失敗しました。", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {contest_json_path} の読み込み中に予期せぬエラーが発生しました: {e}", file=sys.stderr)
        sys.exit(1)

    # 6. Cargoバイナリ名を形成 (例: "abc406_a")
    # cargo_bin_name = f"{contest_id}_{problem_label}"
    cargo_bin_name = f"{task_id}"
    print(f"INFO: 対象のCargoバイナリ名: {cargo_bin_name}")

    # 7. cargo build コマンドを構築して実行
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
        print(f"INFO: コマンド実行: RUSTFLAGS=\"{env['RUSTFLAGS']}\" `{' '.join(build_command)}` (in directory: `{cargo_project_root}`)")
    else:
        print(f"INFO: コマンド実行: `{' '.join(build_command)}` (in directory: `{cargo_project_root}`)")

    try:
        # check=False にして、エラー時もプロセス情報を取得できるようにする
        # text=False (デフォルト) のままにして、stdout/stderr をバイト列で受け取る
        process = subprocess.run(
            build_command,
            cwd=cargo_project_root, # ビルドコンテキストは個別のCargo.tomlがある場所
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
