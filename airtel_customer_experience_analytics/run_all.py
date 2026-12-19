import subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for mod in ["src.generate_data","src.part_a","src.part_b","src.part_c","src.part_d","src.part_e"]:
    print("\n==",mod,"==",flush=True)
    subprocess.run([sys.executable,"-m",mod],cwd=ROOT,check=True)
(ROOT/"outputs/run_manifest.json").write_text(json.dumps({
 "project":"Airtel synthetic customer experience analytics","snapshot_end":"2026-10-31",
 "python":sys.version.split()[0],"stages":["generate_data","part_a","part_b","part_c","part_d","part_e"],
 "outputs":sorted(p.name for p in (ROOT/"outputs").glob("*") if p.is_file())
},indent=2))
print("\nComplete. See README.md and outputs/.")
