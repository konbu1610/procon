import os
import subprocess
import sys
import random
from multiprocessing import Pool

exe0 = "./a.out"
exe1 = "./b.out"
run_num = 10000

class Input:
    s = int()
    t = int()
    x = int()

    def __init__(self, i):
        self.s = random.randint(0, 23)
        self.t = random.randint(0, 23)
        self.x = random.randint(0, 23)
        while self.s == self.t:
            self.t = random.randint(0, 23)
    
    def to_str(self):
        return str(self.s) + " " + str(self.t) + " " +str(self.x)

def run_test(i):
    if i%10 == 0:
        print(i)
    input_text = Input(i).to_str().strip()
    p0 = subprocess.run([exe0], input=input_text, stdout=subprocess.PIPE, text=True)
    res0 = p0.stdout.strip()
    p1 = subprocess.run([exe1], input=input_text, stdout=subprocess.PIPE, text=True)
    res1 = p1.stdout.strip()
    if res0 != res1:
        print("invalit case")
        print(input_text)
        print(exe0+" output: "+res0)
        print(exe1+" output: "+res1)
    
if __name__ == "__main__":
    # for i in range(run_num):
    #     run_test(i)
    #     if i%1000==0:
    #         print("Done " + str(i) + "Case!!")
    p = Pool(32) # プロセス数をxに設定
    res = p.map(run_test, range(run_num)) 
