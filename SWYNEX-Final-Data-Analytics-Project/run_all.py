"""Run the whole pipeline: clean -> analyse -> build dashboard data.  Usage: python run_all.py"""
import subprocess
import sys

STEPS = [
    [sys.executable, "src/clean_data.py", "data/raw/dirty_cafe_sales.csv", "data/cleaned/cleaned_cafe_sales.csv",
     "--rules", "cafe", "--keep-numeric-nulls"],
    [sys.executable, "src/eda.py"],
    [sys.executable, "src/build_data.py"],
]
for step in STEPS:
    print(">", " ".join(step[1:]))
    subprocess.run(step, check=True)
print("Done. Open dashboard/index.html in a browser.")
