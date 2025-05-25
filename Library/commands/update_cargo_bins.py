#!/usr/bin/env python3
import os
import sys
import json
import toml # 外部ライブラリ: pip install toml でインストールしてください

def main():
    if len(sys.argv) < 2:
        print("使用方法: python3 update_cargo_bins.py <コンテストディレクトリへのパス>", file=sys.stderr)
        sys.exit(1)

    contest_dir_arg = sys.argv[1]
    contest_dir_abs_path = os.path.abspath(contest_dir_arg)

    if not os.path.isdir(contest_dir_abs_path):
        print(f"エラー: コンテストディレクトリが見つかりません: {contest_dir_abs_path}", file=sys.stderr)
        sys.exit(1)

    script_path = os.path.abspath(__file__)
    commands_dir = os.path.dirname(script_path)
    library_dir = os.path.dirname(commands_dir)
    procon_root_dir = os.path.dirname(library_dir)

    print(f"INFO: Procon ルートディレクトリ: {procon_root_dir}")
    print(f"INFO: 対象コンテストディレクトリ: {contest_dir_abs_path}")

    cargo_toml_path = os.path.join(procon_root_dir, "Cargo.toml")
    contest_json_path = os.path.join(contest_dir_abs_path, "contest.acc.json")

    if not os.path.exists(contest_json_path):
        print(f"エラー: {contest_json_path} が見つかりません。", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(cargo_toml_path):
        print(f"エラー: procon/Cargo.toml ({cargo_toml_path}) が見つかりません。", file=sys.stderr)
        sys.exit(1)

    try:
        with open(contest_json_path, 'r', encoding='utf-8') as f:
            contest_data = json.load(f)
    except Exception as e:
        print(f"エラー: {contest_json_path} の読み込みまたは解析に失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    tasks = contest_data.get("tasks")
    if not isinstance(tasks, list):
        print(f"エラー: {contest_json_path} に 'tasks' 配列が見つからないか、リストではありません。", file=sys.stderr)
        sys.exit(1)

    try:
        with open(cargo_toml_path, 'r', encoding='utf-8') as f:
            cargo_data = toml.load(f)
    except Exception as e:
        print(f"エラー: {cargo_toml_path} の読み込みまたは解析に失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    if 'bin' not in cargo_data:
        cargo_data['bin'] = []
    elif not isinstance(cargo_data['bin'], list):
        print(f"エラー: {cargo_toml_path} の 'bin' が配列ではありません。手動での修正が必要です。", file=sys.stderr)
        sys.exit(1)

    entries_processed_count = 0
    entries_updated_count = 0
    entries_added_count = 0

    for task in tasks:
        task_id = task.get("id")
        task_directory_info = task.get("directory")

        if not task_id or not isinstance(task_directory_info, dict):
            print(f"警告: 'id' または 'directory' 情報が不足しているタスクをスキップします: {task}", file=sys.stderr)
            continue

        problem_dir_name = task_directory_info.get("path")
        submit_file = task_directory_info.get("submit", "main.rs")

        if not problem_dir_name:
            print(f"警告: タスク {task_id} の 'directory.path' 情報が不足しているためスキップします。", file=sys.stderr)
            continue

        problem_main_rs_abs_path = os.path.join(contest_dir_abs_path, problem_dir_name, submit_file)
        bin_path_relative_to_procon = os.path.relpath(problem_main_rs_abs_path, procon_root_dir)
        bin_path_relative_to_procon = bin_path_relative_to_procon.replace(os.sep, '/')

        # 更新または新規追加するエントリのデータ
        current_task_bin_data = {
            "name": task_id,
            "path": bin_path_relative_to_procon
        }

        found_and_updated = False
        # Cargo.toml 内の既存の bin エントリを走査
        for i, existing_bin_entry in enumerate(cargo_data['bin']):
            if isinstance(existing_bin_entry, dict) and existing_bin_entry.get('name') == task_id:
                # 同じ名前の既存エントリを見つけた場合、path を更新
                if existing_bin_entry.get('path') != bin_path_relative_to_procon:
                    print(f"INFO: バイナリ '{task_id}' を更新します。(旧パス: {existing_bin_entry.get('path')}, 新パス: {bin_path_relative_to_procon})")
                    cargo_data['bin'][i]['path'] = bin_path_relative_to_procon
                    entries_updated_count += 1
                else:
                    # パスも同じ場合は変更なし
                    print(f"INFO: バイナリ '{task_id}' は既に最新です (パス: {bin_path_relative_to_procon})。")
                found_and_updated = True
                break # この task_id の処理は完了

        if not found_and_updated:
            # この task_id の既存エントリが見つからなかった場合、新規追加
            print(f"INFO: バイナリ '{task_id}' (パス: '{bin_path_relative_to_procon}') を新規追加します。")
            cargo_data['bin'].append(current_task_bin_data)
            entries_added_count += 1
        
        entries_processed_count +=1


    if entries_updated_count > 0 or entries_added_count > 0:
        try:
            with open(cargo_toml_path, 'w', encoding='utf-8') as f:
                toml.dump(cargo_data, f)
            print(f"SUCCESS: {cargo_toml_path} を更新しました。({entries_added_count}件追加, {entries_updated_count}件更新)")
        except Exception as e:
            print(f"エラー: 更新されたデータを {cargo_toml_path} に書き込めませんでした: {e}", file=sys.stderr)
            sys.exit(1)
    elif entries_processed_count > 0 :
         print(f"INFO: {cargo_toml_path} に追加または更新するバイナリエントリはありませんでした (既存エントリは最新)。")
    else:
        print(f"INFO: {contest_json_path} から処理するタスクが見つかりませんでした。")

if __name__ == "__main__":
    main()
