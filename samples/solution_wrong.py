import sys

data = sys.stdin.read().strip().splitlines()
if data:
    print(len(data) + 1)