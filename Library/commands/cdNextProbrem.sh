#!/usr/bin/zsh

nxt=$(python3 `dirname ${0}`/nextProbDir.py `pwd`)
echo $nxt
cd "$nxt"
if [ -f "main.cpp" ]; then
    code -g "main.cpp:26:5"
elif [ -f "main.rs" ]; then
    code -g "main.rs:20:9"

else
    :
fi

# echo `pwd`
