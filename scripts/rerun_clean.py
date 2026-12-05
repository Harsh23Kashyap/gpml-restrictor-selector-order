"""Clean rerun: runs the unmodified sealed runner from a copy in results/rerun-1/pkg with bytecode off, in one receipt."""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COPY = os.path.join(PKG, "results", "rerun-1", "pkg")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
env.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1"})
cmd = [PY, "-B", os.path.join(COPY, "scripts", "run_extension.py")]
receipt = os.path.join(PKG, "results", "rerun-1", "rerun-receipt.json.gz")
integrity.run_with_receipt(cmd, receipt, cwd=COPY, timeout=3600, env=env)
