import hashlib, json, sqlite3
from datetime import datetime, timedelta, timezone
from .config import ANONYMIZE_IPS, DATA_DIR, DB_PATH, RETENTION_DAYS

def connect():
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DB_PATH,check_same_thread=False,timeout=15); db.row_factory=sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, src_ip TEXT, dst_ip TEXT, src_port INTEGER, dst_port INTEGER, protocol TEXT, attack_type TEXT, confidence REAL, severity TEXT, status TEXT DEFAULT 'ACTIVE', explanation TEXT, features TEXT);
        CREATE TABLE IF NOT EXISTS actions(id INTEGER PRIMARY KEY, event_id INTEGER, timestamp TEXT NOT NULL, action TEXT, target_ip TEXT, duration_minutes INTEGER, status TEXT, requires_approval INTEGER DEFAULT 0, actor TEXT, note TEXT);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, actor TEXT, operation TEXT, details TEXT);
        CREATE INDEX IF NOT EXISTS idx_events_time ON events(timestamp); CREATE INDEX IF NOT EXISTS idx_events_attack ON events(attack_type);
        """)

def now(): return datetime.now(timezone.utc).isoformat()
def mask(ip): return "anon-"+hashlib.sha256(ip.encode()).hexdigest()[:10] if ANONYMIZE_IPS else ip
def audit(operation,details,actor="system"):
    with connect() as db: db.execute("INSERT INTO audit(timestamp,actor,operation,details) VALUES(?,?,?,?)",(now(),actor,operation,json.dumps(details)))

def add_event(meta,prediction,explanation=""):
    severity = "INFO" if not prediction["is_threat"] else ("CRITICAL" if prediction["confidence"]>=.92 and prediction["label"] in ["DDoS","DoS"] else "HIGH" if prediction["confidence"]>=.8 else "MEDIUM")
    with connect() as db:
        cur=db.execute("INSERT INTO events(timestamp,src_ip,dst_ip,src_port,dst_port,protocol,attack_type,confidence,severity,explanation,features) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (meta.get("timestamp",now()),mask(meta.get("src_ip","0.0.0.0")),mask(meta.get("dst_ip","0.0.0.0")),meta.get("src_port",0),meta.get("dst_port",0),meta.get("protocol","TCP"),prediction["label"],prediction["confidence"],severity,explanation,json.dumps(meta.get("features",{}))))
        return cur.lastrowid,severity

def rows(query,args=()):
    with connect() as db:return [dict(r) for r in db.execute(query,args).fetchall()]
def get_events(limit=200,attack=None,severity=None,search=None):
    where=[]; args=[]
    if attack: where.append("attack_type=?"); args.append(attack)
    if severity: where.append("severity=?"); args.append(severity)
    if search: where.append("(src_ip LIKE ? OR dst_ip LIKE ? OR attack_type LIKE ?)"); args += [f"%{search}%"]*3
    clause=" WHERE "+" AND ".join(where) if where else ""
    return rows(f"SELECT * FROM events{clause} ORDER BY id DESC LIMIT ?",args+[limit])
def statistics():
    base=rows("SELECT COUNT(*) total, SUM(CASE WHEN attack_type!='Normal' THEN 1 ELSE 0 END) threats, SUM(CASE WHEN status='ACTIVE' AND attack_type!='Normal' THEN 1 ELSE 0 END) active, SUM(CASE WHEN status='BLOCKED' THEN 1 ELSE 0 END) blocked FROM events")[0]
    base["attack_distribution"]={r["attack_type"]:r["n"] for r in rows("SELECT attack_type,COUNT(*) n FROM events GROUP BY attack_type")}
    base["severity_distribution"]={r["severity"]:r["n"] for r in rows("SELECT severity,COUNT(*) n FROM events GROUP BY severity")}
    base["timeline"]=rows("SELECT substr(timestamp,1,16) minute,COUNT(*) events,SUM(CASE WHEN attack_type!='Normal' THEN 1 ELSE 0 END) threats FROM events GROUP BY minute ORDER BY minute DESC LIMIT 60")[::-1]
    return base
def add_action(event_id,action,target_ip,duration=0,status="SIMULATED",requires_approval=False,actor="analyst",note=""):
    with connect() as db:
        cur=db.execute("INSERT INTO actions(event_id,timestamp,action,target_ip,duration_minutes,status,requires_approval,actor,note) VALUES(?,?,?,?,?,?,?,?,?)",(event_id,now(),action,mask(target_ip),duration,status,int(requires_approval),actor,note))
        if event_id: db.execute("UPDATE events SET status=? WHERE id=?",("BLOCKED" if "BLOCK" in action else "ACKNOWLEDGED",event_id))
    audit("prevention_action",{"event_id":event_id,"action":action,"status":status},actor); return cur.lastrowid
def cleanup():
    cutoff=(datetime.now(timezone.utc)-timedelta(days=RETENTION_DAYS)).isoformat()
    with connect() as db:return db.execute("DELETE FROM events WHERE timestamp < ?",(cutoff,)).rowcount

init_db()
