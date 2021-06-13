import os
dirs = ['src', 'input', 'tester', 'mgr', 'test', 'exe', 'tmp']
for d in dirs:
    os.makedirs('./'+d, exist_ok=True)