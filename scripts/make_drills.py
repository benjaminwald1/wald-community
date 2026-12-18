"""Prints practice chats made by code (not by an AI) as lesson lines, the same format as lessons/*.jsonl.
    python scripts/make_drills.py 5            # 5 drills
    python scripts/make_drills.py 5 --seed 7   # different ones"""
import argparse, json
from wald_env import drills

p = argparse.ArgumentParser()
p.add_argument("n", type=int, nargs="?", default=5)
p.add_argument("--seed", type=int, default=0)
a = p.parse_args()
for convo, memory in drills(a.n, seed=a.seed):
    row = {"turns": [{"user": u, "wald": w} for u, w in convo], "license": "CC0-1.0", "source": "made by tools/drills.py", "author": "drills.py", "language": "en"}
    if memory:
        row["memory"] = memory
    print(json.dumps(row, ensure_ascii=False))
