from contextlib import asynccontextmanager
import csv, io, json
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sentinel.config import AUTO_BLOCK_CONFIDENCE, CLASSES, FEATURES, REPORT_PATH
from sentinel.database import add_action, add_event, audit, cleanup, get_events, rows, statistics
from sentinel.predictor import predictor
from sentinel.simulator import Simulator, sample

def process(meta):
    prediction=predictor.predict(meta.get("features",{})); explanation=""
    event_id,severity=add_event(meta,prediction,explanation)
    prevention=None
    if prediction["is_threat"] and prediction["confidence"]>=AUTO_BLOCK_CONFIDENCE:
        high_impact=severity=="CRITICAL"; status="PENDING_APPROVAL" if high_impact else "SIMULATED"
        prevention={"id":add_action(event_id,"TEMPORARY_BLOCK",meta["src_ip"],15,status,high_impact,"auto-response"),"status":status,"simulated":True}
    return {"event_id":event_id,"severity":severity,"prediction":prediction,"prevention":prevention}
simulator=Simulator(process)

@asynccontextmanager
async def lifespan(app):
    cleanup(); yield; simulator.stop()
app=FastAPI(title="Sentinel AI API",version="1.0.0",description="Offline-safe enterprise threat detection capstone API",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])

class Flow(BaseModel):
    src_ip:str="10.0.0.10"; dst_ip:str="10.0.0.1"; src_port:int=50000; dst_port:int=443; protocol:str="TCP"; features:dict[str,float]=Field(default_factory=dict)
class Simulation(BaseModel):
    mode:str="Mixed"; rate:float=2; count:int|None=None
class Action(BaseModel):
    event_id:int|None=None; action:str; target_ip:str; duration_minutes:int=0; requires_approval:bool=False; approved:bool=False; note:str=""
class Robustness(BaseModel):
    scenario:str="DDoS"; perturbation:float=0.25; samples:int=100
class DemoLogin(BaseModel):
    username:str=Field(max_length=80); password:str=Field(max_length=128); src_ip:str="10.10.0.25"

@app.get("/")
def root():return {"name":"Sentinel AI","status":"operational","safety":"Prevention and attacks are simulated only","docs":"/docs"}
@app.get("/demo-target",include_in_schema=False)
def demo_target():return FileResponse("demo_target/index.html",media_type="text/html")
@app.get("/health")
def health():return {"status":"healthy","model_loaded":True,"model_version":predictor.version,"classes":list(predictor.model.classes_),"database":True}
@app.post("/predict")
def predict(flow:Flow):
    meta=flow.model_dump(); meta["features"]["destination_port"]=meta["features"].get("destination_port",flow.dst_port)
    return process(meta)
@app.post("/explain")
def explain(flow:Flow,top_n:int=Query(8,ge=1,le=12)):return predictor.explain(flow.features,top_n)
@app.get("/events")
def events(limit:int=Query(200,le=2000),attack:str|None=None,severity:str|None=None,search:str|None=None):return {"events":get_events(limit,attack,severity,search)}
@app.get("/events/export")
def export():
    records=get_events(50000); out=io.StringIO(); fields=list(records[0]) if records else ["id","timestamp","attack_type"]
    writer=csv.DictWriter(out,fieldnames=fields); writer.writeheader(); writer.writerows(records)
    return Response(out.getvalue(),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=sentinel_events.csv"})
@app.get("/statistics")
def stats():return statistics()
@app.get("/model/performance")
def performance():return json.loads(REPORT_PATH.read_text(encoding="utf-8"))
@app.post("/simulation/start")
def start(req:Simulation):
    if req.mode not in CLASSES+["Mixed"]:raise HTTPException(400,"Unsupported scenario")
    simulator.start(req.mode,req.rate,req.count); audit("simulation_started",req.model_dump()); return status()
@app.post("/simulation/pause")
def pause():simulator.pause(); return status()
@app.post("/simulation/resume")
def resume():simulator.resume(); return status()
@app.post("/simulation/stop")
def stop():simulator.stop(); return status()
@app.post("/simulation/reset")
def reset():simulator.reset(); return status()
@app.get("/simulation/status")
def status():return {"running":simulator.running,"paused":simulator.pause_event.is_set(),"mode":simulator.mode,"rate":simulator.rate,"remaining":simulator.remaining}
@app.post("/simulation/one/{scenario}")
def one(scenario:str):
    if scenario not in CLASSES:raise HTTPException(400,"Unsupported scenario")
    meta=sample(scenario); result=process(meta); result["generated_event"]=meta; result["pipeline"]=["Data Ingestion","Feature Engineering","ML Prediction","XAI Explanation","Alert","Prevention"]
    result["explanation"]=predictor.explain(meta["features"]); return result
@app.post("/demo/login")
def demo_login(req:DemoLogin):
    """Isolated demo login. Passwords are compared in memory and never stored."""
    normalized_username=req.username.strip().lower()
    normalized_password=req.password.strip()
    accepted=normalized_username=="analyst" and normalized_password=="sentinel-demo"
    meta=sample("Normal" if accepted else "Brute Force")
    meta.update({"src_ip":req.src_ip,"dst_ip":"10.10.0.10","dst_port":443,"protocol":"HTTPS"})
    if not accepted:
        meta["features"]["failed_logins"]=max(25,meta["features"]["failed_logins"])
    result=process(meta)
    audit("demo_login",{"username":normalized_username[:3]+"***","accepted":accepted,"event_id":result["event_id"]},"demo-user")
    return {"authenticated":accepted,"message":"Demo access granted" if accepted else "Demo access denied","event":meta,"detection":result,"password_stored":False}
@app.post("/prevention/actions")
def prevention(req:Action):
    high=req.action in ["PERMANENT_BLOCK","CONNECTION_REJECT"]
    status="PENDING_APPROVAL" if (high and not req.approved) else "SIMULATED"
    action_id=add_action(req.event_id,req.action,req.target_ip,req.duration_minutes,status,high,"analyst",req.note)
    return {"id":action_id,"status":status,"simulated":True,"message":"No host firewall was modified."}
@app.get("/prevention/actions")
def actions():return {"actions":rows("SELECT * FROM actions ORDER BY id DESC LIMIT 500")}
@app.post("/robustness/evaluate")
def robustness(req:Robustness):
    if req.scenario not in CLASSES or req.scenario=="Normal":raise HTTPException(400,"Choose a threat scenario")
    n=max(20,min(req.samples,500)); original=[]; modified=[]; mitigated=[]
    for _ in range(n):
        meta=sample(req.scenario); f=meta["features"]; p=predictor.predict(f); original.append(p)
        changed={k:(v*(1-req.perturbation) if k in ["packets_per_second","syn_count","unique_ports","failed_logins"] else v) for k,v in f.items()}
        q=predictor.predict(changed); modified.append(q)
        invalid=any(v<0 or v>1e9 for v in changed.values()); mitigated.append(q["is_threat"] or q["anomaly"] or invalid)
    detected=lambda xs:sum(x["is_threat"] for x in xs)/n
    return {"scenario":req.scenario,"samples":n,"original_detection_rate":detected(original),"modified_detection_rate":detected(modified),"false_negative_rate":1-detected(modified),"mitigated_detection_rate":sum(mitigated)/n,"original_mean_confidence":sum(x["confidence"] for x in original)/n,"modified_mean_confidence":sum(x["confidence"] for x in modified)/n,"mitigation":"Input bounds validation plus Isolation Forest anomaly flag","measured":True}
@app.get("/audit")
def audits():return {"audit":rows("SELECT * FROM audit ORDER BY id DESC LIMIT 500")}
