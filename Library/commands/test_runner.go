package main

import (
	"bufio"
	"bytes"
	"context"
	"fmt"

	// "io"
	"log"
	"math/rand"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

/*
Build:
	go build test_runner.go
Run:
	./test_runner
*/

// TestCaseResult は1つのテストケースの結果を保持します
type TestCaseResult struct {
	Index          int
	Input          string
	Output1        string
	Error1         string
	Program1Stderr string
	Output2        string
	Error2         string
	Program2Stderr string
	Status         string // "PASSED", "FAILED", "ERROR", "TIMEOUT_ERROR", "CRITICAL_ERROR"
	ErrorMessage   string // クリティカルエラー用
}

// RunProgramResult はプログラム実行結果を保持します
type RunProgramResult struct {
	StdOut   string
	StdErr   string
	ExitCode int
	TimedOut bool
	ErrorMsg string // 実行自体のエラー
}

// generateRandomInput はランダムな入力を生成します
func generateRandomInput() string {
	T := 1
	N := rand.Intn(20) + 1 // 1 から 20

	var A, B []string
	for i := 0; i < N; i++ {
		A = append(A, strconv.Itoa(rand.Intn(N)+1)) // 1 から N
		B = append(B, strconv.Itoa(rand.Intn(N)+1))
	}

	var sb strings.Builder
	sb.WriteString(strconv.Itoa(T) + "\n")
	sb.WriteString(strconv.Itoa(N) + "\n")
	sb.WriteString(strings.Join(A, " ") + "\n")
	sb.WriteString(strings.Join(B, " ") + "\n")
	return sb.String()
}

// runProgram は指定されたプログラムを実行し、結果を返します
func runProgram(executablePath, inputText string, timeoutSeconds int) RunProgramResult {
	var result RunProgramResult

	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(timeoutSeconds)*time.Second)
	defer cancel()

	// 実行ファイルのフルパスを取得しようと試みる (相対パスの場合)
	absPath, err := filepath.Abs(executablePath)
	if err != nil {
		result.ErrorMsg = fmt.Sprintf("実行ファイルのパス解決に失敗: %s, %v", executablePath, err)
		return result
	}

	cmd := exec.CommandContext(ctx, absPath)
	cmd.Stdin = strings.NewReader(inputText)

	var stdoutBuf, stderrBuf bytes.Buffer
	cmd.Stdout = &stdoutBuf
	cmd.Stderr = &stderrBuf

	err = cmd.Start()
	if err != nil {
		result.ErrorMsg = fmt.Sprintf("プログラムの開始に失敗: %s, %v", absPath, err)
		return result
	}

	err = cmd.Wait()

	result.StdOut = strings.TrimSpace(stdoutBuf.String())
	result.StdErr = strings.TrimSpace(stderrBuf.String())

	if ctx.Err() == context.DeadlineExceeded {
		result.TimedOut = true
		result.ErrorMsg = "プログラムがタイムアウトしました。"
		// タイムアウトした場合、プロセスがまだ生きている可能性があるのでkillする
		if cmd.Process != nil {
			cmd.Process.Kill()
		}
		return result
	}

	if err != nil {
		if exitError, ok := err.(*exec.ExitError); ok {
			result.ExitCode = exitError.ExitCode()
			result.ErrorMsg = fmt.Sprintf("プログラムがエラー終了しました (終了コード: %d)", result.ExitCode)
		} else {
			result.ErrorMsg = fmt.Sprintf("プログラム実行中に予期せぬエラー: %v", err)
			result.ExitCode = -1 // 不明なエラー
		}
	} else {
		result.ExitCode = 0
	}

	return result
}

// trimOutput は文字列の前後の空白や改行を削除します
func trimOutput(s string) string {
	return strings.TrimSpace(s)
}

// runSingleTestCase は1つのテストケースを実行し、結果をチャネルに送信します
func runSingleTestCase(
	testCaseIndex int,
	numTotalTests int,
	program1Path string,
	program2Path string,
	timeoutSeconds int,
	resultsChan chan<- TestCaseResult,
	wg *sync.WaitGroup,
) {
	defer wg.Done()
	fmt.Printf("--- テストケース %d/%d 処理中 ---\n", testCaseIndex+1, numTotalTests)

	var tcResult TestCaseResult
	tcResult.Index = testCaseIndex
	tcResult.Input = generateRandomInput()

	res1 := runProgram(program1Path, tcResult.Input, timeoutSeconds)
	res2 := runProgram(program2Path, tcResult.Input, timeoutSeconds)

	tcResult.Output1 = res1.StdOut
	tcResult.Error1 = res1.ErrorMsg
	tcResult.Program1Stderr = res1.StdErr

	tcResult.Output2 = res2.StdOut
	tcResult.Error2 = res2.ErrorMsg
	tcResult.Program2Stderr = res2.StdErr

	if res1.ErrorMsg != "" && !res1.TimedOut && res1.ExitCode != 0 { // 実行自体のエラーではなく、プログラムがエラー終了した場合
		// Error1 には既に runProgram で設定されたメッセージが入っている
	} else if res1.ErrorMsg != "" { // 実行自体のエラー
		// Error1 には既に runProgram で設定されたメッセージが入っている
	}

	if res2.ErrorMsg != "" && !res2.TimedOut && res2.ExitCode != 0 {
		// Error2 には既に runProgram で設定されたメッセージが入っている
	} else if res2.ErrorMsg != "" {
		// Error2 には既に runProgram で設定されたメッセージが入っている
	}

	if res1.TimedOut || res2.TimedOut {
		tcResult.Status = "TIMEOUT_ERROR"
	} else if res1.ErrorMsg != "" || res2.ErrorMsg != "" || res1.ExitCode != 0 || res2.ExitCode != 0 {
		tcResult.Status = "ERROR"
	} else if tcResult.Output1 == tcResult.Output2 {
		tcResult.Status = "PASSED"
	} else {
		tcResult.Status = "FAILED"
	}
	resultsChan <- tcResult
}

func main() {
	rand.Seed(time.Now().UnixNano()) // 乱数シードの初期化

	// --- 設定項目 ---
	program1Path := "./a.out"
	program2Path := "./b.out"
	numTests := 1000 // テストケースの数
	failedLogFile := "failed_tests.txt"
	showDetailsOnStdout := false
	timeoutSeconds := 5
	maxWorkers := 0 // 0でCPUコア数に依存 (runtime.NumCPU())
	// --- 設定項目ここまで ---

	if maxWorkers <= 0 {
		maxWorkers = runtime.NumCPU()
		if maxWorkers <= 0 {
			maxWorkers = 1
		} // 念のため
	}

	resultsChan := make(chan TestCaseResult, numTests)
	var wg sync.WaitGroup

	// ワーカプールのような動作をさせるためのセマフォ
	// (同時に実行するゴルーチンの数を制限する)
	semaphore := make(chan struct{}, maxWorkers)

	for i := 0; i < numTests; i++ {
		wg.Add(1)
		semaphore <- struct{}{} // ワーカースロットを確保
		go func(idx int) {
			defer func() { <-semaphore }() // ワーカースロットを解放
			runSingleTestCase(idx, numTests, program1Path, program2Path, timeoutSeconds, resultsChan, &wg)
		}(i)
	}

	wg.Wait()
	close(resultsChan)

	var results []TestCaseResult
	for res := range resultsChan {
		results = append(results, res)
	}

	// 結果をテストケース番号順にソート
	sort.Slice(results, func(i, j int) bool {
		return results[i].Index < results[j].Index
	})

	// 既存のログファイルをクリア
	logFile, err := os.OpenFile(failedLogFile, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0644)
	if err != nil {
		log.Fatalf("ログファイルを開けません: %v", err)
	}
	defer logFile.Close()
	logWriter := bufio.NewWriter(logFile)

	cntFailed := 0
	for _, res := range results {
		isProblem := (res.Status == "FAILED" || res.Status == "ERROR" || res.Status == "TIMEOUT_ERROR" || res.Status == "CRITICAL_ERROR")

		if showDetailsOnStdout || isProblem {
			fmt.Printf("--- テストケース %d/%d ---\n", res.Index+1, numTests)
			fmt.Printf("入力:\n%s\n", trimOutput(res.Input)) // 入力もtrimして表示

			if res.Error1 != "" {
				fmt.Printf("プログラム1でエラーが発生しました:\n%s\n", res.Error1)
			} else {
				fmt.Printf("プログラム1の出力:\n%s\n", res.Output1)
			}
			if res.Program1Stderr != "" {
				fmt.Printf("プログラム1の標準エラー出力:\n%s\n", res.Program1Stderr)
			}

			if res.Error2 != "" {
				fmt.Printf("プログラム2でエラーが発生しました:\n%s\n", res.Error2)
			} else {
				fmt.Printf("プログラム2の出力:\n%s\n", res.Output2)
			}
			if res.Program2Stderr != "" {
				fmt.Printf("プログラム2の標準エラー出力:\n%s\n", res.Program2Stderr)
			}
		}
		statusSymbol := "✅"
		if isProblem {
			statusSymbol = "❌"
		}
		fmt.Printf("結果: %s %s\n", res.Status, statusSymbol)

		if isProblem {
			cntFailed++
			if _, err := logWriter.WriteString(fmt.Sprintf("--- テストケース %d/%d ---\n", res.Index+1, numTests)); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
			if _, err := logWriter.WriteString(fmt.Sprintf("入力:\n%s\n", trimOutput(res.Input))); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
			if _, err := logWriter.WriteString(fmt.Sprintf("プログラム1の出力:\n%s\nエラー1: %s\n標準エラー1:\n%s\n", res.Output1, res.Error1, res.Program1Stderr)); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
			if _, err := logWriter.WriteString(fmt.Sprintf("プログラム2の出力:\n%s\nエラー2: %s\n標準エラー2:\n%s\n", res.Output2, res.Error2, res.Program2Stderr)); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
			if _, err := logWriter.WriteString(fmt.Sprintf("結果: %s ❌\n", res.Status)); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
			if _, err := logWriter.WriteString("----------------------------------------\n\n"); err != nil {
				log.Printf("ログ書き込みエラー: %v", err)
			}
		}
		if showDetailsOnStdout || isProblem {
			fmt.Println("----------------------------------------\n")
		}
	}
	logWriter.Flush()

	fmt.Printf("テスト完了: %d ケース中 %d ケースが失敗しました。\n", numTests, cntFailed)
	if cntFailed > 0 {
		fmt.Printf("失敗したケースの詳細は %s を確認してください。\n", failedLogFile)
	}
}
