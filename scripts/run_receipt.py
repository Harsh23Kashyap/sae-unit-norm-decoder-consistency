"""Runs one command and keeps a gzip receipt (stdout, stderr, exit code, seconds). Usage: run_receipt.py <receipt.json.gz> <timeout_s> -- <cmd ...>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
from prt import integrity

receipt, timeout, sep, *cmd = sys.argv[1:]
assert sep == "--" and cmd
r = integrity.run_with_receipt(cmd, receipt, timeout=int(timeout))
sys.stdout.write(r["stdout"][-2000:])
sys.stderr.write(r["stderr"][-2000:])
sys.exit(1 if r["timed_out"] else r["returncode"])
