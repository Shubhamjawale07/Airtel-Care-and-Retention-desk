import math
from datetime import datetime
from .common import OUT,read,js
def cdf(z):
 t=1/(1+.2316419*abs(z));d=.3989423*math.exp(-z*z/2)
 p=1-d*t*(.3193815+t*(-.3565638+t*(1.781478+t*(-1.821256+t*1.330274))))
 return p if z>=0 else 1-p
def wilson(k,n):
 p=k/n;z=1.96;den=1+z*z/n;mid=(p+z*z/(2*n))/den
 half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
 return [mid-half,mid+half]
def main():
 ts=read(OUT/"clean_tickets.csv");g={};ok=[]
 for x in ts:
  if x["status"]!="resolved":continue
  h=(datetime.fromisoformat(x["resolved_at"])-datetime.fromisoformat(x["created_at"])).total_seconds()/3600
  v=h<=48;ok.append(v);g.setdefault(x["priority"],[]).append(v)
 n=len(ok);k=sum(ok);rate=k/n;se=math.sqrt(.9*.1/n);z=(rate-.9)/se
 a=g["high"];b=g["low"];pool=(sum(a)+sum(b))/(len(a)+len(b))
 se2=math.sqrt(pool*(1-pool)*(1/len(a)+1/len(b)));z2=(sum(a)/len(a)-sum(b)/len(b))/se2
 result={"sla_definition":"resolved within 48 hours","target_rate":.90,"resolved_ticket_count":n,
  "within_48h_count":k,"observed_rate":round(rate,5),"wilson_95_ci":[round(v,5) for v in wilson(k,n)],
  "one_sided_test_H0_p_0_90_H1_p_below_0_90":{"z":round(z,4),"p_value":round(cdf(z),6)},
  "high_vs_low_two_proportion_test":{"high_n":len(a),"low_n":len(b),"high_rate":round(sum(a)/len(a),5),
  "low_rate":round(sum(b)/len(b),5),"z":round(z2,4),"p_value":round(2*(1-cdf(abs(z2))),6)},
  "method_note":"Large-sample normal approximations; association is not causation."}
 js(OUT/"part_c_statistics.json",result);print("Part C complete: 48h rate",rate)
if __name__=="__main__":main()
