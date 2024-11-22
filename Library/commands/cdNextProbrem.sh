#!/usr/bin/zsh

nxt=$(python3 `dirname ${0}`/nextProbDir.py `pwd`)
echo $nxt
cd "$nxt"
code "main.cpp"
# echo `pwd`
