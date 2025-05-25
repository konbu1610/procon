#!/usr/bin/zsh

acc new $1 --template rust -d rust_$1 -f
cd rust_$1

# Pythonスクリプトのパス
# newAcc_rust.sh が procon/ にある場合
# PYTHON_SCRIPT_PATH="Library/commands/update_cargo_bins.py"
# もし newAcc_rust.sh が別の場所にある場合は、procon ルートからの相対パスか絶対パスを指定
PROCON_ROOT=$(cd "$(dirname "$0")/../../" && pwd) # 例: newAcc_rust.sh が procon/scripts にある場合
PYTHON_SCRIPT_PATH="$PROCON_ROOT/Library/commands/update_cargo_bins.py"


# Pythonスクリプトに渡すコンテストディレクトリの絶対パスを取得
# (相対パスでも動作しますが、絶対パスの方が確実性が高い場合があります)
ABSOLUTE_CONTEST_DIR_PATH=$(cd "$CONTEST_DIR_PATH" && pwd)

echo "procon/Cargo.toml を更新しています..."
if python3 "$PYTHON_SCRIPT_PATH" "$ABSOLUTE_CONTEST_DIR_PATH"; then
  echo "procon/Cargo.toml の更新が完了しました。"
else
  echo "エラー: procon/Cargo.toml の更新に失敗しました。"
  # 必要に応じてエラー処理を追加
fi