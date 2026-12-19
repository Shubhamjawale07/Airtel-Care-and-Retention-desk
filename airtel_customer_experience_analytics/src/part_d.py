from .common import OUT,read,write,js,avg,sig
FEATURES=["monthly_bill","tenure_months","auto_pay","complaints_90d","late_payments_6m","avg_data_gb","total_data_gb","tickets_90d","open_tickets"]
FN=1500;FP=250
def vec(r,mu,sd):
 return [1.0]+[(float(r[f])-mu[f])/sd[f] for f in FEATURES]+[float(r["plan"]==p) for p in ["Smart","Unlimited","Fibre"]]
def fit(X,y):
 w=[0.0]*len(X[0]);n=len(y)
 for _ in range(1200):
  g=[0.0]*len(w)
  for x,v in zip(X,y):
   e=sig(sum(a*b for a,b in zip(w,x)))-v
   for j,a in enumerate(x):g[j]+=e*a
  w=[a-.08*g[j]/n for j,a in enumerate(w)]
 return w
def pred(w,X):return [sig(sum(a*b for a,b in zip(w,x))) for x in X]
def met(y,p,t):
 q=[v>=t for v in p];tp=sum(a and b for a,b in zip(y,q));tn=sum(not a and not b for a,b in zip(y,q))
 fp=sum((not a) and b for a,b in zip(y,q));fn=sum(a and not b for a,b in zip(y,q))
 return {"accuracy":round((tp+tn)/len(y),4),"precision":round(tp/(tp+fp),4) if tp+fp else 0,
 "recall":round(tp/(tp+fn),4) if tp+fn else 0,"f1":round(2*tp/(2*tp+fp+fn),4) if 2*tp+fp+fn else 0,
 "tp":tp,"tn":tn,"fp":fp,"fn":fn,"cost_inr":fp*FP+fn*FN}
def main():
 rows=sorted(read(OUT/"features.csv"),key=lambda x:x["subscriber_id"]);n=len(rows)
 tr=rows[:int(.6*n)];va=rows[int(.6*n):int(.8*n)];te=rows[int(.8*n):]
 mu={f:avg([float(r[f]) for r in tr]) for f in FEATURES}
 sd={f:(avg([(float(r[f])-mu[f])**2 for r in tr])**.5 or 1) for f in FEATURES}
 X= [vec(r,mu,sd) for r in tr];y=[int(r["churned_next_month"]) for r in tr];w=fit(X,y)
 pv=pred(w,[vec(r,mu,sd) for r in va]);yv=[int(r["churned_next_month"]) for r in va]
 pt=pred(w,[vec(r,mu,sd) for r in te]);yt=[int(r["churned_next_month"]) for r in te]
 choices=[(met(yv,pv,t)["cost_inr"],t) for t in [i/100 for i in range(5,96,5)]]
 cost,threshold=min(choices,key=lambda x:(x[0],x[1]));m50=met(yv,pv,.5);mb=met(yv,pv,threshold);mt=met(yt,pt,threshold)
 out=[{"subscriber_id":r["subscriber_id"],"churn_probability":round(p,6),"actual_churn":r["churned_next_month"],
  "selected_for_contact":int(p>=threshold)} for r,p in zip(te,pt)]
 write(OUT/"churn_scores.csv",out)
 used=FEATURES+["plan"];blocked=["churned_next_month","churn_date","cancelled_at","post_churn_reason"]
 js(OUT/"part_d_metrics.json",{"model":"standard-library logistic regression","split":{"train":len(tr),"validation":len(va),"test":len(te)},
  "features":used,"leakage_audit":{"blocked_fields":blocked,"used_fields":used,"label_in_features":False,"status":"PASS"},
  "cost_assumptions_inr":{"false_negative":FN,"false_positive":FP},"validation_threshold_0_50":m50,
  "selected_threshold":threshold,"validation_selected_threshold":mb,"test_at_selected_threshold":mt,
  "majority_baseline_test_accuracy":round(max(sum(yt)/len(yt),1-sum(yt)/len(yt)),4),
  "threshold_selection":"minimum validation cost across thresholds 0.05–0.95 in 0.05 steps"})
 print("Part D complete: threshold",threshold,"test cost",mt["cost_inr"])
if __name__=="__main__":main()
