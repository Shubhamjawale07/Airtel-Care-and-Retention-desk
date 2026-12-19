from pathlib import Path
import csv,json,math
ROOT=Path(__file__).resolve().parents[1]
ST=ROOT/"data/standins"; OUT=ROOT/"outputs"; OUT.mkdir(exist_ok=True)
def read(path):
 with open(path,newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def write(path,rows,fields=None):
 rows=list(rows); fields=fields or (list(rows[0]) if rows else [])
 with open(path,"w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def js(path,obj):Path(path).write_text(json.dumps(obj,indent=2,sort_keys=True),encoding="utf-8")
def sig(z):return 1/(1+math.exp(-max(-30,min(30,z))))
def avg(x):return sum(x)/len(x) if x else 0
