import random,csv,json
from datetime import date,timedelta
from .common import ST
def dump(p,rows):
 with open(p,"w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 ST.mkdir(parents=True,exist_ok=True);r=random.Random(26031)
 subs=[]
 plans=["Basic","Smart","Unlimited","Fibre"]; bills={"Basic":199,"Smart":399,"Unlimited":699,"Fibre":999}
 for i in range(1,1201):
  plan=r.choice(plans);ten=r.randint(1,72);auto=r.randint(0,1);comp=r.choices([0,1,2,3,4],[42,28,17,9,4])[0];late=r.randint(0,3)
  prob=max(.02,min(.75,.08+.055*comp+.045*late+(.10 if not auto else 0)-min(ten,48)*.001))
  subs.append({"subscriber_id":f"S{i:05d}","name":f"Customer {i:04d}","phone":f"9{r.randint(100000000,999999999)}",
   "plan":plan,"monthly_bill":bills[plan],"tenure_months":ten,"auto_pay":auto,"complaints_90d":comp,
   "late_payments_6m":late,"status":"active","churned_next_month":int(r.random()<prob)})
 messy=[]
 for s in subs:
  x=dict(s)
  if r.random()<.08:x["plan"]=" "+x["plan"].upper()+" "
  if r.random()<.05:x["subscriber_id"]=" "+x["subscriber_id"]+" "
  messy.append(x)
 messy.append(dict(messy[10]))
 messy.append({"subscriber_id":"","name":"Bad","phone":"123","plan":"mystery","monthly_bill":"-2","tenure_months":"x",
  "auto_pay":"maybe","complaints_90d":"-1","late_payments_6m":"0","status":"active","churned_next_month":"0"})
 dump(ST/"subscribers_messy.csv",messy)
 usage=[]
 for s in subs:
  base={"Basic":4.5,"Smart":12,"Unlimited":28,"Fibre":90}[s["plan"]]
  for m in ["2026-05","2026-06","2026-07","2026-08","2026-09","2026-10"]:
   usage.append({"subscriber_id":s["subscriber_id"],"month":m,"data_gb":round(max(.2,r.gauss(base,base*.22)),2),
    "voice_minutes":r.randint(20,900),"sms_count":r.randint(0,120)})
 dump(ST/"usage.csv",usage)
 tickets=[];start=date(2026,8,1);cats=["Billing","Network","Recharge","Fibre","Account"]
 for i in range(1,2101):
  created=start+timedelta(days=r.randint(0,91));pri=r.choices(["low","medium","high"],[.45,.40,.15])[0]
  resolved=r.random()<{"low":.90,"medium":.86,"high":.82}[pri];hours=max(1,r.gauss({"low":42,"medium":30,"high":18}[pri],22))
  rt=created+timedelta(hours=hours) if resolved else None
  tickets.append({"ticket_id":f"T{i:06d}","subscriber_id":r.choice(subs)["subscriber_id"],
   "created_at":created.isoformat()+"T"+f"{r.randint(0,23):02d}:00:00",
   "resolved_at":rt.isoformat()+"T"+f"{r.randint(0,23):02d}:00:00" if rt else "",
   "priority":pri,"category":r.choice(cats),"status":"resolved" if resolved else "open",
   "channel":r.choice(["app","call","store","web"]),"csat":str(r.randint(1,5)) if resolved and r.random()<.8 else ""})
 tickets += [dict(tickets[0]),{"ticket_id":"","subscriber_id":"S99999","created_at":"bad","resolved_at":"",
  "priority":"urgent","category":"Other","status":"open","channel":"web","csat":""}]
 (ST/"ticket_service.json").write_text(json.dumps({"page_size":100,"rate_limit_once_on_page":2,"records":tickets},indent=2))
 policies=[
 {"id":"P1","title":"Billing dispute","text":"Customers may raise a billing dispute through the fictional app help section or support channel. A disputed amount is reviewed; payment is not automatically reversed. Do not promise a refund before review."},
 {"id":"P2","title":"Network troubleshooting","text":"For connectivity issues, restart the device, check coverage settings, and record the affected location and time. Persistent issues should be escalated to network support."},
 {"id":"P3","title":"Recharge not reflected","text":"If a recharge is not reflected, verify the transaction reference and allow a fictional processing window of up to 30 minutes. If still missing, raise a recharge investigation."},
 {"id":"P4","title":"Fibre service appointment","text":"For home-fibre faults, capture router status lights and preferred callback window. Route unresolved line faults to fibre support."},
 {"id":"P5","title":"Account security","text":"Never ask for passwords, one-time passcodes, full payment-card details or account recovery secrets. Use the approved secure channel."}]
 (ST/"policies.json").write_text(json.dumps(policies,indent=2))
 print(f"Generated {len(subs)} subscribers, {len(usage)} usage rows, {len(tickets)} ticket records.")
if __name__=="__main__":main()
