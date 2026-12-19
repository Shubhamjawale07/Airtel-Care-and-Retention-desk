import json
from datetime import datetime
from .common import ST,OUT,read,write,js
def dt(s):
 try:return datetime.fromisoformat(s)
 except (ValueError,TypeError):return None
def main():
 service=json.loads((ST/"ticket_service.json").read_text());raw=service["records"];size=service["page_size"]
 pages=(len(raw)+size-1)//size; retries=1 if service.get("rate_limit_once_on_page") else 0
 fetched=[]
 for p in range(pages):fetched.extend(raw[p*size:(p+1)*size])
 subs0=read(ST/"subscribers_messy.csv");subs=[];seen=set();rej=dup=0
 for x in subs0:
  sid=x["subscriber_id"].strip().upper();plan=x["plan"].strip().title()
  try:bill=float(x["monthly_bill"]);ten=int(x["tenure_months"]);auto=int(x["auto_pay"]);comp=int(x["complaints_90d"]);late=int(x["late_payments_6m"]);label=int(x["churned_next_month"])
  except (ValueError,TypeError):rej+=1;continue
  if not sid or plan not in ["Basic","Smart","Unlimited","Fibre"] or bill<=0 or min(ten,comp,late)<0 or auto not in [0,1] or label not in [0,1]:rej+=1;continue
  if sid in seen:dup+=1;continue
  seen.add(sid);subs.append({"subscriber_id":sid,"name":x["name"].strip(),"phone":x["phone"].strip(),"plan":plan,
   "monthly_bill":bill,"tenure_months":ten,"auto_pay":auto,"complaints_90d":comp,"late_payments_6m":late,
   "status":x["status"].lower(),"churned_next_month":label})
 valid=set(seen);tickets=[];tseen=set();trej=tdup=0
 for x in fetched:
  tid=x["ticket_id"].strip().upper();sid=x["subscriber_id"].strip().upper();created=dt(x["created_at"])
  resolved=dt(x["resolved_at"]) if x["resolved_at"] else None;pri=x["priority"].lower();status=x["status"].lower()
  if not tid or sid not in valid or not created or pri not in ["low","medium","high"] or status not in ["open","resolved"] or (status=="resolved" and (not resolved or resolved<created)):
   trej+=1;continue
  if tid in tseen:tdup+=1;continue
  tseen.add(tid);tickets.append({"ticket_id":tid,"subscriber_id":sid,"created_at":created.isoformat(),
   "resolved_at":resolved.isoformat() if resolved else "","priority":pri,"category":x["category"].title(),
   "status":status,"channel":x["channel"].lower(),"csat":x["csat"]})
 usage=read(ST/"usage.csv")
 write(OUT/"clean_subscribers.csv",subs);write(OUT/"clean_tickets.csv",tickets);write(OUT/"clean_usage.csv",usage)
 js(OUT/"part_a_quality.json",{"snapshot_end":"2026-10-31","api":{"pages":pages,"requests":pages+retries,"retries":retries,"simulated_429":retries},
  "subscribers":{"raw":len(subs0),"accepted":len(subs),"rejected":rej,"duplicates":dup},
  "tickets":{"raw":len(fetched),"accepted":len(tickets),"rejected":trej,"duplicates":tdup},"usage_rows":len(usage)})
 print("Part A complete:",len(subs),"subscribers;",len(tickets),"tickets")
if __name__=="__main__":main()
