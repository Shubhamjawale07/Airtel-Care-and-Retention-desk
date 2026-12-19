import sqlite3
from .common import OUT,read,write,js
def main():
 db=OUT/"airtel_analytics.sqlite"
 if db.exists():db.unlink()
 c=sqlite3.connect(db);c.executescript('''
 PRAGMA foreign_keys=ON;
 CREATE TABLE subscribers(subscriber_id TEXT PRIMARY KEY,name TEXT NOT NULL,phone TEXT NOT NULL,
 plan TEXT NOT NULL CHECK(plan IN ('Basic','Smart','Unlimited','Fibre')),monthly_bill REAL CHECK(monthly_bill>0),
 tenure_months INTEGER CHECK(tenure_months>=0),auto_pay INTEGER CHECK(auto_pay IN (0,1)),
 complaints_90d INTEGER CHECK(complaints_90d>=0),late_payments_6m INTEGER CHECK(late_payments_6m>=0),
 status TEXT,churned_next_month INTEGER CHECK(churned_next_month IN (0,1)));
 CREATE TABLE usage(subscriber_id TEXT REFERENCES subscribers,month TEXT,data_gb REAL CHECK(data_gb>=0),
 voice_minutes INTEGER,sms_count INTEGER,PRIMARY KEY(subscriber_id,month));
 CREATE TABLE tickets(ticket_id TEXT PRIMARY KEY,subscriber_id TEXT REFERENCES subscribers,created_at TEXT,
 resolved_at TEXT,priority TEXT CHECK(priority IN ('low','medium','high')),category TEXT,status TEXT,channel TEXT,csat TEXT);
 CREATE INDEX ticket_subscriber_idx ON tickets(subscriber_id);
 ''')
 s=read(OUT/"clean_subscribers.csv");u=read(OUT/"clean_usage.csv");t=read(OUT/"clean_tickets.csv")
 c.executemany("INSERT INTO subscribers VALUES (?,?,?,?,?,?,?,?,?,?,?)",[(x["subscriber_id"],x["name"],x["phone"],x["plan"],float(x["monthly_bill"]),int(x["tenure_months"]),int(x["auto_pay"]),int(x["complaints_90d"]),int(x["late_payments_6m"]),x["status"],int(x["churned_next_month"])) for x in s])
 c.executemany("INSERT INTO usage VALUES (?,?,?,?,?)",[(x["subscriber_id"],x["month"],float(x["data_gb"]),int(x["voice_minutes"]),int(x["sms_count"])) for x in u])
 c.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?,?)",[(x["ticket_id"],x["subscriber_id"],x["created_at"],x["resolved_at"] or None,x["priority"],x["category"],x["status"],x["channel"],x["csat"] or None) for x in t]);c.commit()
 integrity=c.execute("PRAGMA integrity_check").fetchone()[0];fk=len(c.execute("PRAGMA foreign_key_check").fetchall())
 ua={x[0]:x[1:] for x in c.execute("SELECT subscriber_id,AVG(data_gb),SUM(data_gb) FROM usage GROUP BY subscriber_id")}
 ta={x[0]:x[1:] for x in c.execute("SELECT subscriber_id,COUNT(*),SUM(status='open') FROM tickets GROUP BY subscriber_id")}
 feats=[]
 for x in s:
  a=ua.get(x["subscriber_id"],(0,0));b=ta.get(x["subscriber_id"],(0,0))
  feats.append({"subscriber_id":x["subscriber_id"],"plan":x["plan"],"monthly_bill":x["monthly_bill"],
   "tenure_months":x["tenure_months"],"auto_pay":x["auto_pay"],"complaints_90d":x["complaints_90d"],
   "late_payments_6m":x["late_payments_6m"],"avg_data_gb":round(a[0],3),"total_data_gb":round(a[1],3),
   "tickets_90d":b[0],"open_tickets":b[1],"churned_next_month":x["churned_next_month"]})
 write(OUT/"features.csv",feats)
 status=c.execute("SELECT status,COUNT(*) FROM tickets GROUP BY status").fetchall()
 plans=c.execute("SELECT plan,COUNT(*),ROUND(AVG(monthly_bill),2) FROM subscribers GROUP BY plan").fetchall()
 js(OUT/"part_b_metrics.json",{"sqlite_integrity":integrity,"foreign_key_violations":fk,"subscriber_rows":len(s),
  "usage_rows":len(u),"ticket_rows":len(t),"feature_rows":len(feats),"normalized_source_rows":len(s)+len(u)+len(t),
  "ticket_status_counts":[{"status":a,"count":b} for a,b in status],
  "plan_summary":[{"plan":a,"subscribers":b,"avg_bill":d} for a,b,d in plans]})
 c.close();print("Part B complete: SQLite integrity",integrity,"features",len(feats))
if __name__=="__main__":main()
