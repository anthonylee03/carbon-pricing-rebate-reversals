import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(root / ".cache"))
for stage in ("01_make_sample", "02_simulate_burden", "04_sensitivity", "03_plot_results"):
    print(stage, flush=True)
    subprocess.run([sys.executable, str(root / "src" / (stage + ".py"))], cwd=root, check=True)
