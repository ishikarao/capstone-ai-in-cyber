import random, threading, time
from datetime import datetime, timezone
from .config import CLASSES, FEATURES

PROFILES={
"Normal":[900,18,22,9000,18000,45,30000,.5,.1,443,2,0],"DDoS":[1200,3500,60,900000,12000,3500,900000,1700,8,80,3,0],
"DoS":[4500,1400,15,500000,5000,700,260000,500,15,80,1,0],"Brute Force":[25000,150,120,30000,18000,18,2200,60,12,22,2,35],
"Port Scanning":[4000,240,8,9000,600,95,3500,130,75,445,80,0],"Botnet":[70000,80,75,70000,65000,5,3500,8,9,8080,12,2]}

def sample(label):
    if label=="Mixed": label=random.choice(list(PROFILES))
    values=[max(0,v*random.uniform(.72,1.28)) for v in PROFILES[label]]
    features=dict(zip(FEATURES,values)); features["destination_port"]=PROFILES[label][9]
    private=lambda: f"10.{random.randint(0,20)}.{random.randint(0,255)}.{random.randint(1,254)}"
    return {"timestamp":datetime.now(timezone.utc).isoformat(),"src_ip":private(),"dst_ip":private(),"src_port":random.randint(1024,65535),"dst_port":int(features["destination_port"]),"protocol":random.choice(["TCP","TCP","UDP"]),"features":features,"scenario_label":label}

class Simulator:
    def __init__(self,handler): self.handler=handler; self.thread=None; self.stop_event=threading.Event(); self.pause_event=threading.Event(); self.mode="Mixed"; self.rate=2; self.remaining=None
    @property
    def running(self): return bool(self.thread and self.thread.is_alive())
    def start(self,mode="Mixed",rate=2,count=None):
        self.mode,self.rate,self.remaining=mode,max(.2,min(rate,20)),count; self.stop_event.clear(); self.pause_event.clear()
        if not self.running: self.thread=threading.Thread(target=self._run,daemon=True); self.thread.start()
    def _run(self):
        while not self.stop_event.is_set() and (self.remaining is None or self.remaining>0):
            if self.pause_event.is_set(): time.sleep(.2); continue
            self.handler(sample(self.mode))
            if self.remaining is not None:self.remaining-=1
            time.sleep(1/self.rate)
    def pause(self): self.pause_event.set()
    def resume(self): self.pause_event.clear()
    def stop(self): self.stop_event.set()
    def reset(self): self.stop(); self.remaining=None

