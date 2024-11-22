import sys

args = sys.argv
if len(args) < 2:
    print("error!!")
    sys.stdout.write("./")
else :
    cur = args[1].split('/')[-1]
    if len(cur)==1:
        nxt = chr(ord(cur)+1)
        sys.stdout.write("../"+nxt)
    else:
        sys.stdout.write("./a")

    
    