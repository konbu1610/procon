import random
import subprocess
import sys
import concurrent.futures

def generate_random_input():
    """
    制約に基づいてランダムな入力を生成します。
    この関数は、テスト対象のプログラムの入力仕様に合わせて変更してください。

    例: 1行目に整数 N (1 <= N <= 10)、2行目以降に N 個の整数 (-100 <= val <= 100)
    """
    T = 1
    N = random.randint(1, 20)
    A = []
    B = []
    for _ in range(N):
        A.append(str(random.randint(1, N)))
        B.append(str(random.randint(1, N)))
    # 標準入力として渡すために、改行で連結し、末尾にも改行を追加します。
    res = str(T) + "\n"
    res += str(N) + "\n"
    res += " ".join(A) + "\n"
    res += " ".join(B) + "\n"
    return res

def run_program(executable_path, input_text):
    """
    指定されたプログラムを実行し、標準出力を返します。
    エラーが発生した場合は、None とエラーメッセージを返します。
    """
    try:
        # プログラムの実行ファイルがカレントディレクトリにない場合や、
        # 実行権限がない場合は、フルパスで指定するか、
        # sys.executable のようなものでPythonスクリプトを指定することも検討してください。
        # 例: process = subprocess.run([sys.executable, executable_path], ...)
        process = subprocess.run(
            [executable_path],
            input=input_text,
            capture_output=True,
            text=True,        # 出力をテキストとして扱う
            check=False,      # returncodeが0でなくても例外を発生させない
            timeout=5         # タイムアウト設定（秒）
        )
        if process.returncode != 0:
            return None, f"プログラムがエラー終了しました (終了コード: {process.returncode})\n標準エラー出力:\n{process.stderr}"
        return process.stdout, None
    except subprocess.TimeoutExpired:
        return None, "プログラムがタイムアウトしました。"
    except FileNotFoundError:
        return None, f"実行ファイルが見つかりません: {executable_path}"
    except Exception as e:
        return None, f"プログラム実行中に予期せぬエラーが発生しました: {e}"

def run_single_test_case(test_case_index, num_total_tests, program1_path, program2_path):
    """1つのテストケースを実行し、結果を返す"""
    print(f"--- テストケース {test_case_index + 1}/{num_total_tests} 処理中 ---")
    random_input = generate_random_input()

    output1, error1 = run_program(program1_path, random_input)
    output2, error2 = run_program(program2_path, random_input)

    processed_output1 = output1.strip() if output1 is not None else None
    processed_output2 = output2.strip() if output2 is not None else None

    result_status = "ERROR"
    if processed_output1 is not None and processed_output2 is not None:
        if processed_output1 == processed_output2:
            result_status = "PASSED"
        else:
            result_status = "FAILED"

    return {
        "index": test_case_index,
        "input": random_input,
        "output1": processed_output1, "error1": error1,
        "output2": processed_output2, "error2": error2,
        "status": result_status
    }

def main():
    # --- 設定項目 ---
    # 比較したい2つのプログラムの実行ファイルへの絶対パスを指定してください。
    # 例: program1_path = "/full/path/to/your/program1_executable"
    # 例: program2_path = "/full/path/to/your/program2_executable"
    # もしPythonスクリプトを実行したい場合は、以下のように指定します。
    # program1_path = "/full/path/to/your/script1.py" # この場合、run_program内で [sys.executable, executable_path] のように実行
    program1_path = "./a.out" # TODO: 1つ目のプログラムのパスに書き換えてください
    program2_path = "./b.out" # TODO: 2つ目のプログラムのパスに書き換えてください
    num_tests = 1000 # テストケースの数
    failed_log_file = "failed_tests.txt" # 失敗したテストケースを記録するファイル名
    show_details_on_stdout = False # Trueにすると、各テストケースの入力と出力を標準出力に表示
    max_workers = None # 並列実行するワーカースレッドの最大数 (NoneでCPUコア数に依存)
    # --- 設定項目ここまで ---

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(run_single_test_case, i, num_tests, program1_path, program2_path) for i in range(num_tests)]
        for future in concurrent.futures.as_completed(futures):
            try:
                results.append(future.result())
            except Exception as e:
                # 個別のテストケース実行中の予期せぬエラー（run_single_test_case内でキャッチされなかったもの）
                # 通常はrun_single_test_case内で処理されるはず
                print(f"テストケース実行中に予期せぬエラー: {e}")
                results.append({ # エラーがあったことを示すダミーの結果
                    "index": -1, # 不正なインデックスとしてマーク
                    "status": "CRITICAL_ERROR",
                    "error_message": str(e)
                })

    # 結果をテストケース番号順にソート
    results.sort(key=lambda r: r["index"])

    # 既存のログファイルをクリア（毎回新しいログを残す場合）
    with open(failed_log_file, "w", encoding="utf-8") as f:
        f.write("") # ファイルを空にする

    cnt_failed = 0
    for res in results:
        if res["index"] == -1: # クリティカルエラーの処理
            print(f"--- テストケース (不明) でクリティカルエラー ---")
            print(f"エラーメッセージ: {res.get('error_message', 'N/A')}")
            print("-" * 30 + "\n")
            cnt_failed +=1 # クリティカルエラーも失敗としてカウント
            continue

        if show_details_on_stdout or res["status"] == "FAILED" or res["status"] == "ERROR":
            print(f"--- テストケース {res['index'] + 1}/{num_tests} ---")
            print(f"入力:\n{res['input'].strip()}")
            if res["error1"]:
                print(f"プログラム1でエラーが発生しました:\n{res['error1']}")
            else:
                print(f"プログラム1の出力:\n{res['output1']}")

            if res["error2"]:
                print(f"プログラム2でエラーが発生しました:\n{res['error2']}")
            else:
                print(f"プログラム2の出力:\n{res['output2']}")
            print(f"結果: {res['status']} {'✅' if res['status'] == 'PASSED' else '❌'}")

        if res["status"] == "FAILED" or res["status"] == "ERROR":
            cnt_failed += 1
            # 失敗したケースをファイルに記録
            with open(failed_log_file, "a", encoding="utf-8") as f:
                f.write(f"--- テストケース {res['index'] + 1}/{num_tests} ---\n")
                f.write(f"入力:\n{res['input'].strip()}\n")
                f.write(f"プログラム1の出力:\n{res['output1']}\nエラー1: {res['error1']}\n")
                f.write(f"プログラム2の出力:\n{res['output2']}\nエラー2: {res['error2']}\n")
                f.write(f"結果: {res['status']} ❌\n")
                f.write("-" * 30 + "\n\n")
        if show_details_on_stdout or res["status"] == "FAILED" or res["status"] == "ERROR":
            print("-" * 30 + "\n")

    print(f"テスト完了: {num_tests} ケース中 {cnt_failed} ケースが失敗しました。")
    if cnt_failed > 0:
        print(f"失敗したケースの詳細は {failed_log_file} を確認してください。")

if __name__ == "__main__":
    main()