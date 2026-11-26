import os, time
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

API=os.getenv("SENTINEL_API_URL","http://localhost:8000")
SCENARIO_PREVIEWS={
    "Normal":{
        "title":"Routine HTTPS session",
        "summary":"A client exchanges balanced request and response traffic with a familiar service.",
        "pseudo":"SIMULATED client -> web_service: HTTPS request\nSIMULATED web_service -> client: HTTPS response\nrepeat at a normal, variable interval",
        "indicators":["Balanced forward/backward packets","Low failure count","Small number of destination ports"],
    },
    "DDoS":{
        "title":"Distributed traffic flood pattern",
        "summary":"Many simulated sources converge on one service at an abnormal aggregate rate.",
        "pseudo":"for source in ISOLATED_SIMULATED_CLIENTS:\n    emit_flow(source, demo_service, high_packet_rate)\n# No packets are transmitted by Sentinel AI",
        "indicators":["Many apparent sources","Very high packets per second","Shared destination service","Strong forward-flow imbalance"],
    },
    "DoS":{
        "title":"Single-source service exhaustion pattern",
        "summary":"One simulated source repeatedly generates unusually dense flows toward one service.",
        "pseudo":"source = ISOLATED_DEMO_SOURCE\nrepeat simulated_event_count times:\n    emit_flow(source, demo_service, sustained_high_rate)\n# Feature records only; no network connection",
        "indicators":["Concentrated source","Sustained high rate","High SYN count","Minimal response traffic"],
    },
    "Brute Force":{
        "title":"Repeated authentication-failure pattern",
        "summary":"The offline record resembles repeated failed logins against an authentication service.",
        "pseudo":"for demo_identity in SYNTHETIC_IDENTITIES:\n    record_failed_login(demo_identity, isolated_auth_service)\n# No password attempts or login requests are made",
        "indicators":["High failed-login count","Repeated service port","Longer session duration","Many short request/response pairs"],
    },
    "Port Scanning":{
        "title":"Reconnaissance-like port fan-out",
        "summary":"One offline source record touches an unusually broad set of destination ports.",
        "pseudo":"for port in ISOLATED_DEMO_PORT_SET:\n    record_connection_probe(demo_host, port)\n# This is pseudocode; Sentinel AI never opens sockets",
        "indicators":["High unique-port count","Small payloads","Many incomplete handshakes","Elevated reset/SYN flags"],
    },
    "Botnet":{
        "title":"Automated command-and-control-like beacon",
        "summary":"A compromised-host simulation produces periodic, low-volume automated flow records.",
        "pseudo":"while OFFLINE_DEMO_WINDOW_ACTIVE:\n    record_periodic_beacon(simulated_host, isolated_controller)\n# No controller exists and no traffic is transmitted",
        "indicators":["Regular periodic timing","Persistent long duration","Unusual service port","Low-volume automated exchanges"],
    },
    "Mixed":{
        "title":"Mixed SOC event stream",
        "summary":"The generator randomly selects Normal and threat profiles to resemble a busy monitoring queue.",
        "pseudo":"scenario = choose_random(OFFLINE_FLOW_PROFILES)\nrecord = generate_synthetic_features(scenario)\nprediction = sentinel_model.predict(record)",
        "indicators":["Changing classes and severities","Variable confidence","Normal and suspicious records interleaved"],
    },
}
st.set_page_config(page_title="Sentinel AI",page_icon="🛡️",layout="wide",initial_sidebar_state="expanded")
st.markdown("""<style>
.stApp{background:#07111f;color:#dbeafe}.stSidebar{background:#0b1728!important}
[data-testid=stMetric]{background:linear-gradient(145deg,#10233d,#0a1729);border:1px solid #1e3a5f;padding:16px;border-radius:12px}
h1,h2,h3{color:#eff6ff}.risk{border-left:4px solid #22d3ee;padding:12px;background:#0d1d31;border-radius:8px}
.sim{color:#fbbf24;font-weight:700}.stButton>button{border:1px solid #22d3ee;border-radius:8px}
</style>""",unsafe_allow_html=True)

def api(method,path,**kwargs):
    try:
        r=requests.request(method,f"{API}{path}",timeout=30,**kwargs); r.raise_for_status(); return r.json()
    except Exception as e: st.error(f"Backend unavailable: {e}"); return {}
def events(limit=300):return api("GET",f"/events?limit={limit}").get("events",[])
def frame(records):
    df=pd.DataFrame(records)
    if not df.empty and "timestamp" in df:df["timestamp"]=pd.to_datetime(df.timestamp,errors="coerce")
    return df
def metric_row(stats):
    a,b,c,d=st.columns(4); a.metric("Network events",stats.get("total",0)); b.metric("Detected threats",stats.get("threats",0)); c.metric("Active threats",stats.get("active",0)); d.metric("Blocked threats",stats.get("blocked",0))

st.sidebar.title("🛡️ Sentinel AI")
st.sidebar.caption("Enterprise Threat Detection & Prevention")
health=api("GET","/health")
st.sidebar.success(f"Model {health.get('model_version','offline')} • API healthy" if health else "API offline")
page=st.sidebar.radio("Operations",["Overview","Demo Login Target","Live Monitoring","Threat Detection Lab","Explainable AI","Threat Prevention","Adversarial Robustness","Model Performance","Threat History","Privacy & Security","System Architecture"])
st.sidebar.markdown("<p class='sim'>ISOLATED SIMULATION • No real attacks or firewall changes</p>",unsafe_allow_html=True)

if page=="Overview":
    st.title("Security Operations Centre")
    s=api("GET","/statistics"); metric_row(s)
    left,right=st.columns(2)
    attacks=s.get("attack_distribution",{}); severity=s.get("severity_distribution",{})
    with left:
        st.subheader("Attack distribution"); st.plotly_chart(px.bar(x=list(attacks),y=list(attacks.values()),labels={"x":"Classification","y":"Events"},color=list(attacks)),use_container_width=True) if attacks else st.info("Start a simulation to populate telemetry.")
    with right:
        st.subheader("Severity distribution"); st.plotly_chart(px.pie(names=list(severity),values=list(severity.values()),hole=.55),use_container_width=True) if severity else st.info("No events yet.")
    timeline=pd.DataFrame(s.get("timeline",[]))
    if not timeline.empty:st.subheader("Network activity over time");st.plotly_chart(px.line(timeline,x="minute",y=["events","threats"],markers=True),use_container_width=True)
    st.subheader("Recent security alerts"); recent=frame(events(12)); st.dataframe(recent.drop(columns=["features"],errors="ignore"),use_container_width=True,hide_index=True)

elif page=="Demo Login Target":
    st.title("Isolated Demo Login Target")
    st.info("This is a local teaching target. Every attack button creates offline flow features only—no requests are sent to another host.")
    st.markdown(f'<a href="{API}/demo-target" target="_blank" style="display:inline-block;background:#0284c7;color:white;padding:13px 22px;border-radius:9px;text-decoration:none;font-weight:700;margin:4px 0 18px">↗ Open Full Demo Login Portal</a>',unsafe_allow_html=True)
    st.caption("The portal opens in a new tab with a full white company-login design and its own simulation controls.")
    login_side,attack_side=st.columns([1,1.35])
    with login_side:
        st.markdown("### 🔐 Sentinel Portal")
        st.caption("Safe demo credentials: analyst / sentinel-demo")
        with st.form("demo_login"):
            username=st.text_input("Username",placeholder="analyst")
            password=st.text_input("Password",type="password",placeholder="sentinel-demo")
            submitted=st.form_submit_button("Sign in",use_container_width=True)
        if submitted:
            login_result=api("POST","/demo/login",json={"username":username,"password":password,"src_ip":"10.10.0.25"})
            login_detection=login_result.get("detection",{}); login_detection["generated_event"]=login_result.get("event",{})
            st.session_state["target_result"]=login_detection
            if login_result.get("authenticated"):st.success("Demo access granted. The model observed Normal traffic.")
            else:st.error("Demo access denied. The failed attempt was analysed as security telemetry.")
        st.markdown("---")
        st.caption("Target details")
        st.code("target: isolated-login.local\nservice: HTTPS /login\naddress: 10.10.0.10\nenforcement: simulated",language="text")
    with attack_side:
        st.markdown("### Safe attack simulations")
        st.write("Choose a pattern to send an offline sample through the real detection pipeline.")
        attack_columns=st.columns(2)
        attack_options=[("DDoS","Distributed request flood"),("DoS","Single-source request flood"),("Brute Force","Repeated failed sign-ins"),("Port Scanning","Login-host service discovery"),("Botnet","Automated beacon/login activity")]
        for index,(scenario,label) in enumerate(attack_options):
            with attack_columns[index%2]:
                if st.button(f"Simulate {scenario}",help=label,use_container_width=True,key=f"target_{scenario}"):
                    st.session_state["target_result"]=api("POST",f"/simulation/one/{scenario}")
                    st.session_state["target_scenario"]=scenario
        if st.button("Run mixed attack sequence",use_container_width=True):
            sequence=[]
            for scenario,_ in attack_options:sequence.append(api("POST",f"/simulation/one/{scenario}"))
            st.session_state["target_sequence"]=sequence;st.session_state["target_result"]=sequence[-1]
            st.success("Five isolated samples passed through detection.")
    target=st.session_state.get("target_result")
    if target:
        st.markdown("### Live security console")
        prediction=target.get("prediction",{}); generated=target.get("generated_event",target.get("event",{}))
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Classification",prediction.get("label","—"));c2.metric("Confidence",f"{prediction.get('confidence',0):.1%}");c3.metric("Severity",target.get("severity","—"));c4.metric("Event ID",target.get("event_id","—"))
        pipeline=target.get("pipeline",["Login request","Feature engineering","ML prediction","Alert","Simulated response"])
        st.markdown("**Pipeline:** "+" → ".join(pipeline))
        if generated:st.code(pd.Series(generated.get("features",{})).to_json(indent=2),language="json")
        if target.get("prevention"):st.warning(f"Prevention result: {target['prevention']['status']} (simulation only)")
        with st.expander("Full detection record"):st.json(target)

elif page=="Live Monitoring":
    st.title("Live Monitoring")
    mode=st.selectbox("Traffic profile",["Mixed","Normal","DDoS","DoS","Brute Force","Port Scanning","Botnet"]); rate=st.slider("Events per second",1,20,3)
    c1,c2,c3,c4=st.columns(4)
    if c1.button("▶ Start",use_container_width=True):api("POST","/simulation/start",json={"mode":mode,"rate":rate})
    if c2.button("⏸ Pause",use_container_width=True):api("POST","/simulation/pause")
    if c3.button("⏯ Resume",use_container_width=True):api("POST","/simulation/resume")
    if c4.button("⏹ Stop",use_container_width=True):api("POST","/simulation/stop")
    st.json(api("GET","/simulation/status"),expanded=False)
    auto=st.toggle("Automatic updates",True)
    live=frame(events(100)); show=["timestamp","src_ip","dst_ip","protocol","attack_type","confidence","severity","status"]
    st.dataframe(live[[c for c in show if c in live]],use_container_width=True,hide_index=True)
    if auto:time.sleep(2);st.rerun()

elif page=="Threat Detection Lab":
    st.title("Threat Detection Lab"); st.info("Events are offline feature records. This lab never emits network traffic.")
    scenario=st.selectbox("Scenario",["Normal","DDoS","DoS","Brute Force","Port Scanning","Botnet","Mixed"]); freq=st.slider("Frequency",1,20,2); count=st.number_input("Number of events",1,1000,10); duration=st.number_input("Maximum demo duration (seconds)",1,300,30)
    preview=SCENARIO_PREVIEWS[scenario]
    st.subheader(f"What this looks like: {preview['title']}")
    st.write(preview["summary"])
    preview_code,preview_signals=st.columns([3,2])
    with preview_code:
        st.caption("Safe, non-executable demonstration pseudocode")
        st.code(preview["pseudo"],language="text")
    with preview_signals:
        st.caption("Evidence a defender would observe")
        for indicator in preview["indicators"]: st.markdown(f"- {indicator}")
    st.warning("This preview explains the pattern without providing or executing a real attack command.")
    if st.button("Run one event through the full pipeline"):
        chosen=scenario if scenario!="Mixed" else "DDoS"; result=api("POST",f"/simulation/one/{chosen}"); st.session_state["lab_result"]=result
    if st.button("Start configured stream"):api("POST","/simulation/start",json={"mode":scenario,"rate":freq,"count":min(int(count),int(freq*duration))});st.success("Stream started.")
    result=st.session_state.get("lab_result")
    if result:
        st.markdown("### Data Ingestion → Feature Engineering → ML Prediction → XAI Explanation → Alert → Prevention")
        st.success(f"Prediction: {result['prediction']['label']} • Confidence: {result['prediction']['confidence']:.1%} • Severity: {result['severity']}")
        evidence=result.get("generated_event",{})
        st.subheader("Generated flow evidence")
        m1,m2,m3,m4=st.columns(4)
        m1.metric("Source",evidence.get("src_ip","—"));m2.metric("Destination",evidence.get("dst_ip","—"));m3.metric("Protocol",evidence.get("protocol","—"));m4.metric("Destination port",evidence.get("dst_port","—"))
        st.code(pd.Series(evidence.get("features",{})).to_json(indent=2),language="json")
        st.subheader("Model decision")
        probabilities=pd.DataFrame({"Class":list(result["prediction"]["probabilities"]),"Probability":list(result["prediction"]["probabilities"].values())})
        st.plotly_chart(px.bar(probabilities,x="Class",y="Probability",color="Class",range_y=[0,1]),use_container_width=True)
        with st.expander("Complete pipeline record"): st.json(result,expanded=True)

elif page=="Explainable AI":
    st.title("Explainable AI")
    scenario=st.selectbox("Select an offline sample",["Normal","DDoS","DoS","Brute Force","Port Scanning","Botnet"])
    if st.button("Generate actual SHAP explanation"):
        result=api("POST",f"/simulation/one/{scenario}"); st.session_state["xai"]=result.get("explanation")
    x=st.session_state.get("xai")
    if x:
        st.metric("Prediction",x["label"],f"{x['confidence']:.1%} confidence");st.markdown(f"<div class='risk'>{x['explanation']}</div>",unsafe_allow_html=True)
        df=pd.DataFrame(x["top_features"]); st.plotly_chart(px.bar(df,x="contribution",y="feature",orientation="h",color="direction",hover_data=["value"]),use_container_width=True);st.dataframe(df,use_container_width=True,hide_index=True)

elif page=="Threat Prevention":
    st.title("Threat Prevention");st.warning("All controls record simulated actions only; they do not change the host firewall.")
    recent=[e for e in events(100) if e.get("attack_type")!="Normal"]; selected=st.selectbox("Threat event",recent,format_func=lambda x:f"#{x['id']} {x['attack_type']} from {x['src_ip']}") if recent else None
    action=st.selectbox("Action",["TEMPORARY_BLOCK","PERMANENT_BLOCK","CONNECTION_REJECT","ACKNOWLEDGE","UNBLOCK"]); duration=st.number_input("Duration (minutes)",0,10080,15); approved=st.checkbox("Human approval confirmed")
    if st.button("Record simulated action",disabled=not selected):st.json(api("POST","/prevention/actions",json={"event_id":selected["id"],"action":action,"target_ip":selected["src_ip"],"duration_minutes":duration,"approved":approved}))
    st.dataframe(frame(api("GET","/prevention/actions").get("actions",[])),use_container_width=True,hide_index=True)

elif page=="Adversarial Robustness":
    st.title("Adversarial Robustness Lab");scenario=st.selectbox("Threat class",["DDoS","DoS","Brute Force","Port Scanning","Botnet"]); perturb=st.slider("Feature reduction",0.05,0.75,0.25); n=st.slider("Offline samples",20,500,100)
    if st.button("Run measured robustness evaluation"):st.session_state["robust"]=api("POST","/robustness/evaluate",json={"scenario":scenario,"perturbation":perturb,"samples":n})
    r=st.session_state.get("robust")
    if r:
        a,b,c=st.columns(3);a.metric("Original detection",f"{r['original_detection_rate']:.1%}");b.metric("Modified detection",f"{r['modified_detection_rate']:.1%}");c.metric("After mitigation",f"{r['mitigated_detection_rate']:.1%}");st.metric("False-negative rate",f"{r['false_negative_rate']:.1%}");st.json(r)

elif page=="Model Performance":
    st.title("Model Performance");m=api("GET","/model/performance");st.warning(m.get("dataset_warning",""));
    a,b,c,d=st.columns(4);a.metric("Accuracy",f"{m.get('accuracy',0):.2%}");b.metric("Macro precision",f"{m.get('macro_precision',0):.2%}");c.metric("Macro recall",f"{m.get('macro_recall',0):.2%}");d.metric("Macro F1",f"{m.get('macro_f1',0):.2%}")
    labels=m.get("classes",[]);matrix=m.get("confusion_matrix",[])
    if matrix:st.plotly_chart(px.imshow(matrix,x=labels,y=labels,text_auto=True,labels={"x":"Predicted","y":"Actual"}),use_container_width=True)
    imp=m.get("feature_importance",{});st.plotly_chart(px.bar(x=list(imp.values()),y=list(imp),orientation="h",labels={"x":"Importance","y":"Feature"}),use_container_width=True);st.json({k:m.get(k) for k in ["model_version","trained_at","dataset","train_samples","test_samples","false_positive_rate"]})

elif page=="Threat History":
    st.title("Threat History");search=st.text_input("Search IP or classification");attack=st.selectbox("Classification",["All","Normal","DDoS","DoS","Brute Force","Port Scanning","Botnet"]);severity=st.selectbox("Severity",["All","INFO","MEDIUM","HIGH","CRITICAL"])
    params={"limit":2000};
    if search:params["search"]=search
    if attack!="All":params["attack"]=attack
    if severity!="All":params["severity"]=severity
    records=api("GET","/events",params=params).get("events",[]);df=frame(records);st.dataframe(df.drop(columns=["features"],errors="ignore"),use_container_width=True,hide_index=True);st.download_button("Export filtered CSV",df.to_csv(index=False).encode(),"sentinel_threat_history.csv","text/csv")

elif page=="Privacy & Security":
    st.title("Privacy & Security");st.markdown("""- IP anonymization is environment-configurable (`SENTINEL_ANONYMIZE_IPS`).
- Log retention is enforced at startup (`SENTINEL_RETENTION_DAYS`).
- Sensitive actions require explicit approval and remain simulated.
- Every prevention and simulation control is audit logged.
- Dashboard/API deployment should be placed behind institutional SSO for production; this capstone uses a documented demo-role boundary.""")
    st.subheader("Audit log");st.dataframe(frame(api("GET","/audit").get("audit",[])),use_container_width=True,hide_index=True)

elif page=="System Architecture":
    st.title("System Architecture")
    st.graphviz_chart('''digraph {rankdir=LR; bgcolor="transparent"; node [shape=box style="rounded,filled" fillcolor="#10233d" fontcolor="white" color="#22d3ee"]; A[label="Offline flow simulator / replay"] -> B[label="Feature validation\n12 flow features"] -> C[label="Random Forest\n6 classes"] -> D[label="SHAP TreeExplainer"] -> E[label="Severity + alert"] -> F[label="Simulated prevention\nHuman approval"] ; E -> G[label="SQLite event store"] -> H[label="FastAPI"] -> I[label="Streamlit SOC"]}''')
    st.markdown("**Technology:** Python, FastAPI, scikit-learn, SHAP, SQLite, Streamlit, Plotly, Docker Compose. The API is the single source of truth for inference, statistics, actions, and audit records.")
