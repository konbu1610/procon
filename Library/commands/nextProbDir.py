import os
import sys
import bisect   
def get_directories(root):
    try:
        entries = os.listdir(root)
        directories = [str(entry) for entry in entries if os.path.isdir(root+entry)]
        directories.sort()
        return directories
    except OSError as e:
        print(f"エラー: ディレクトリの読み込みに失敗しました: {e}", file=sys.stderr)
    return []

def get_nxt_problem(cur:str):
    if len(cur) == 0:
        return 'a'
    if os.path.exists('../'+cur+'/contest.acc.json'):
        files = get_directories('./')
        return './'+files[0]
    else:
        files = get_directories('../')
        id = bisect.bisect_right(files, cur)
        if id == len(files):
            return './'
        return '../'+files[id]

if __name__ == '__main__':        
    args = sys.argv
    if len(args) < 2:
        print("error!!")
        sys.stdout.write("./")
    else :
        cur = args[1].split('/')[-1]
        sys.stdout.write(get_nxt_problem(cur))

    
    