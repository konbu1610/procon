#!/usr/bin/zsh

nxt=$(python3 `dirname ${0}`/nextProbDir.py `pwd`)
echo $nxt
cd "$nxt"
code -g "main.cpp:26:5"
# echo `pwd`
