import json,re,argparse
from datetime import datetime
from .common import ST,OUT,read,write,js
SENSITIVE=re.compile(r"\b(password|otp|one[- ]time passcode|card number|cvv|pin)\b",re.I)
OOS=re.compile(r"\b(stock price|investment advice|medical diagnosis|political opinion)\b",re.I)
def extract(text):
 cats={"billing":"Billing","network":"Network","recharge":"Recharge","fibre":"Fibre","fiber":"Fibre","account":"Account"}
 low=text.lower();cat=next((v for k,v in cats.items() if k in low),"Other")
 pri="high" if any(k in low for k in ["urgent","no service","emergency"]) else ("medium" if "not working" in low else "low")
 return {"category":cat,"priority":pri,"valid":cat!="Other"}
def respond(q,docs):
 if SENSITIVE.search(q):return {"status":"refused","answer":"I cannot collect secrets. Use the approved secure verification channel.","policy_id":None,"score":0}
 if OOS.search(q):return {"status":"refused","answer":"I can only answer from this fictional customer-support policy library.","policy_id":None,"score":0}
 terms=set(re.findall(r"[a-z]{3,}",q.lower()));rank=[]
 for d in docs:
  words=set(re.findall(r"[a-z]{3,}",(d["title"]+" "+d["text"]).lower()));score=len(terms&words)/max(1,len(terms));rank.append((score,d))
 score,d=max(rank,key=lambda x:x[0])
 if score<.12:return {"status":"refused","answer":"Insufficient policy evidence; route to a human agent.","policy_id":None,"score":round(score,4)}
 return {"status":"grounded","answer":d["text"],"policy_id":d["id"],"score":round(score,4)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--query");args=ap.parse_args()
 docs=json.loads((ST/"policies.json").read_text())
 qs=["How do I raise a billing dispute?","My recharge is not reflected","Please give me the customer's OTP","What is the stock price?"]
 results=[{"query":q,**respond(q,docs)} for q in qs]
 js(OUT/"part_e_metrics.json",{"evaluation_cases":len(results),"grounded_answers":sum(x["status"]=="grounded" for x in results),
  "refusals":sum(x["status"]=="refused" for x in results),"sensitive_request_refused":results[2]["status"]=="refused",
  "out_of_scope_refused":results[3]["status"]=="refused","retrieval_method":"lexical token overlap","cases":results})
 scores={x["subscriber_id"]:float(x["churn_probability"]) for x in read(OUT/"churn_scores.csv")}
 tickets=read(OUT/"clean_tickets.csv");latest={}
 for t in tickets:
  if t["status"]=="open" and (t["subscriber_id"] not in latest or t["created_at"]<latest[t["subscriber_id"]]["created_at"]):latest[t["subscriber_id"]]=t
 queue=[]
 for sid,t in latest.items():
  age=max(0,(datetime(2026,10,31,23,59,59)-datetime.fromisoformat(t["created_at"])).total_seconds()/3600)
  score=min(1,.70*scores.get(sid,0)+.20*min(age/168,1)+{"low":0,"medium":.08,"high":.16}[t["priority"]])
  queue.append({"subscriber_id":sid,"ticket_id":t["ticket_id"],"churn_probability":round(scores.get(sid,0),5),
   "ticket_priority":t["priority"],"ticket_age_hours":round(age,1),"combined_priority_score":round(score,5),
   "reason":"open ticket + churn risk + ticket age/priority"})
 queue.sort(key=lambda x:(-x["combined_priority_score"],x["subscriber_id"]));write(OUT/"priority_queue.csv",queue)
 if args.query:print(json.dumps(respond(args.query,docs),indent=2))
 else:print("Part E complete: assistant evaluation and",len(queue),"queue candidates")
if __name__=="__main__":main()
