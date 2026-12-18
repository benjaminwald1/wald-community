"""Loads Wald's tools and drill maker into one namespace, the way the trainer does (the two files expect to share
globals: drills.py uses calc, run_code, random and re from around it)."""
import os, random, re  # noqa: F401  (used by the loaded files)

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = {"__name__": "wald_env", "random": random, "re": re}
for name in ("wald_tools.py", "drills.py"):
    path = os.path.join(HERE, "..", "tools", name)
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ENV)

calc, run_code, outputs_ok, drills = ENV["calc"], ENV["run_code"], ENV["outputs_ok"], ENV["drills"]
