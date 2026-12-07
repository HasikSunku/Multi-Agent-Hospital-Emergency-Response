import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from hospital_map import NODES, POSITIONS, build_graph
from agents import (
    Emergency, EmergencyDetectionAgent, PatientAssessmentAgent,
    RoutePlanningAgent, StaffResourceAgent, AlarmCommunicationAgent,
    MonitoringCoordinationAgent
)

st.set_page_config(page_title="SentinelCare AI| Hospital Command Centre", page_icon="🏥", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { color-scheme: dark; }
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: radial-gradient(ellipse at 48% -15%, #1a3150 0%, #0a1423 48%, #070e19 100%); color:#edf4ff; }
/* Expand the app to the available viewport and reduce unused margins */
.block-container, [data-testid="stAppViewBlockContainer"] {
    max-width: none !important;
    width: 100% !important;
    padding-top: .55rem !important;
    padding-bottom: .75rem !important;
    padding-left: 1.05rem !important;
    padding-right: 1.05rem !important;
}
[data-testid="stHeader"] {
    height: 2rem !important;
    min-height: 2rem !important;
    background: transparent !important;
}
[data-testid="stToolbar"] { top: .25rem !important; }
[data-testid="stVerticalBlock"] { gap: .62rem !important; }
[data-testid="stHorizontalBlock"] { gap: .75rem !important; }
[data-testid="stSidebar"] { min-width: 260px; max-width: 260px; }
[data-testid="stMainBlockContainer"] { padding-top: .35rem !important; }
[data-testid="stSidebar"] { background:#0d1929; border-right:1px solid #243b56; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#172a43,#101f33); padding:10px 12px; border:1px solid #294461; border-radius:13px; box-shadow:0 8px 24px #0002; }
[data-testid="stMetricLabel"] { color:#9eb3cc !important; font-size:.78rem; }
[data-testid="stMetricValue"] { color:#f3f8ff !important; font-family:'Space Grotesk',sans-serif; }
.panel { background:linear-gradient(155deg,rgba(22,39,61,.96),rgba(12,25,42,.96)); border:1px solid #2a425f; border-radius:16px; padding:15px; box-shadow:0 12px 30px #0003; margin-bottom:12px; }
.panel-title { font-family:'Space Grotesk',sans-serif; font-size:1rem; font-weight:700; letter-spacing:.03em; color:#eaf3ff; margin-bottom:10px; }
.eyebrow { color:#72b8ee; font-size:.68rem; font-weight:800; letter-spacing:.15em; text-transform:uppercase; }
.subtle { color:#91a8c2; font-size:.78rem; }
.status-row { display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid #263c55; gap:7px; }
.pill { border-radius:20px; padding:3px 8px; font-size:.64rem; font-weight:800; letter-spacing:.04em; }
.pill-ok { background:#143e35; color:#79e2ba; border:1px solid #236c58; }
.pill-warn { background:#453719; color:#ffd36e; border:1px solid #816329; }
.pill-danger { background:#4a202b; color:#ff8d9c; border:1px solid #8b3c4b; }
.alert-card { background:linear-gradient(100deg,#3a202b,#251d2b); border:1px solid #733a4b; border-left:4px solid #ff5e73; border-radius:11px; padding:10px 11px; margin:8px 0; }
.alert-card-low { background:#322d1d; border:1px solid #68582e; border-left:4px solid #e9b94c; border-radius:11px; padding:10px 11px; margin:8px 0; }
.agent-card { background:#12263b; border:1px solid #294763; border-radius:10px; padding:9px 10px; margin:7px 0; }
div.stButton > button { border-radius:10px; border:1px solid #345574; font-weight:700; }
div.stButton > button[kind="primary"] { background:linear-gradient(90deg,#e34f65,#c93655); border:0; }
[data-testid="stRadio"] > div { gap:5px; }
[data-testid="stRadio"] label { background:#12243a; border:1px solid #2b4561; border-radius:10px; padding:7px 9px; }
hr { border-color:#263c55; }
</style>
""", unsafe_allow_html=True)

DEFAULT_PATIENTS = [
 {"id":"P01","name":"Patient 01","age_group":"Elderly","mobility":"Wheelchair","medical_dependency":"Medium","location":"F1_Ward"},
 {"id":"P02","name":"Patient 02","age_group":"Adult","mobility":"Independent","medical_dependency":"Low","location":"G_OPD"},
 {"id":"P03","name":"Patient 03","age_group":"Adult","mobility":"Critical care","medical_dependency":"High","location":"F1_ICU"},
 {"id":"P04","name":"Patient 04","age_group":"Child","mobility":"Independent","medical_dependency":"Low","location":"F2_Pediatrics"},
 {"id":"P05","name":"Patient 05","age_group":"Elderly","mobility":"Bedridden","medical_dependency":"High","location":"F1_Ward"},
 {"id":"P06","name":"Patient 06","age_group":"Adult","mobility":"Wheelchair","medical_dependency":"Medium","location":"F2_Maternity"},
 {"id":"P07","name":"Patient 07","age_group":"Adult","mobility":"Independent","medical_dependency":"Low","location":"G_ER"},
 {"id":"P08","name":"Patient 08","age_group":"Child","mobility":"Independent","medical_dependency":"Medium","location":"F2_Pediatrics"},
]
for key, value in {
    "patients": pd.DataFrame(DEFAULT_PATIENTS),
    "emergencies": [],
    "results": None,
    "event_log": [],
    "agent_log": [],
    "last_run": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

graph = build_graph()
node_ids = list(NODES)
label = lambda n: NODES[n]["label"]
node_labels = {f"{label(n)} · {NODES[n]['floor']} Floor": n for n in node_ids}

# Sidebar incident console
with st.sidebar:
    st.markdown("## 🚨 Incident Console")
    st.caption("Operator-entered simulation events")
    with st.form("hazard_form", clear_on_submit=True):
        hazard_label = st.selectbox("Incident location", list(node_labels))
        hazard_type = st.selectbox("Hazard category", ["Fire", "Smoke", "Gas leakage", "Structural damage", "Blocked corridor", "Chemical spill"])
        severity = st.select_slider("Severity level", options=["Low", "Medium", "High", "Critical"], value="High")
        add = st.form_submit_button("＋ REGISTER EMERGENCY", use_container_width=True, type="primary")
    if add:
        loc = node_labels[hazard_label]
        if any(e["location"] == loc for e in st.session_state.emergencies):
            st.warning("An incident is already registered at this location.")
        else:
            st.session_state.emergencies.append({"location":loc,"kind":hazard_type,"severity":severity,"time":datetime.now().strftime("%H:%M:%S")})
            st.session_state.event_log.insert(0, f"{datetime.now().strftime('%H:%M:%S')}  INCIDENT REGISTERED · {hazard_type} at {label(loc)} · {severity}")
            st.session_state.results = None
            st.rerun()
    st.divider()
    st.markdown("### 👩‍⚕️ Response resources")
    staff = st.number_input("Available response staff", 0, 50, 5)
    chairs = st.number_input("Wheelchairs", 0, 30, 2)
    stretchers = st.number_input("Stretchers", 0, 30, 2)
    st.caption("Resource availability is simulated.")
    st.divider()
    st.markdown("### Active incident controls")
    if st.session_state.emergencies:
        for i, e in enumerate(list(st.session_state.emergencies)):
            st.markdown(f"**{e['kind']}** · {label(e['location'])}  \n`{e['severity']}` · {e['time']}")
            if st.button("Remove incident", key=f"remove_{i}", use_container_width=True):
                removed = st.session_state.emergencies.pop(i)
                st.session_state.event_log.insert(0, f"{datetime.now().strftime('%H:%M:%S')}  INCIDENT CLEARED · {removed['kind']} at {label(removed['location'])}")
                st.session_state.results = None
                st.rerun()
    else:
        st.caption("No active incidents.")
    if st.session_state.emergencies and st.button("Clear all incidents", use_container_width=True):
        for e in st.session_state.emergencies:
            st.session_state.event_log.insert(0, f"{datetime.now().strftime('%H:%M:%S')}  INCIDENT CLEARED · {e['kind']} at {label(e['location'])}")
        st.session_state.emergencies = []
        st.session_state.results = None
        st.rerun()

# Brand header
h1, h2 = st.columns([4,1])
with h1:
    st.markdown("<div class='eyebrow'>Intelligent healthcare incident response platform</div><h1 style='font-family:Space Grotesk;margin:0;color:#f4f8ff'>🏥 SentinelCare AI</h1><div style='color:#9bb2cc;font-size:.88rem'>Multi-Agent Hospital Emergency Command & Evacuation Centre</div>", unsafe_allow_html=True)
with h2:
    st.markdown("<div style='text-align:right;padding-top:13px'><span class='pill pill-ok'>● SIMULATION ONLINE</span><br><span class='subtle'>COMMAND NODE · 01</span></div>", unsafe_allow_html=True)

# High-visibility incident display bar on the command dashboard.
if st.session_state.emergencies:
    incident_messages = []
    for incident in st.session_state.emergencies:
        incident_messages.append(
            f"🚨 {incident['severity'].upper()} {incident['kind'].upper()} · "
            f"{label(incident['location'])} · REPORTED {incident.get('time','—')}"
        )
    display_text = "     |     ".join(incident_messages)
    st.markdown(
        f"<div style='background:linear-gradient(90deg,#7f1d32,#4a1d2a);border:1px solid #f05269;"
        f"border-radius:10px;padding:12px 16px;margin:10px 0 16px;color:#fff1f2;"
        f"font-weight:800;letter-spacing:.035em;font-size:.88rem'>"
        f"<span style='background:#ff526b;color:#210b10;border-radius:5px;padding:3px 7px;margin-right:9px'>LIVE EMERGENCY DISPLAY</span>"
        f"{display_text}</div>",
        unsafe_allow_html=True
    )
else:
    st.markdown(
        "<div style='background:#12382f;border:1px solid #28745c;border-radius:10px;"
        "padding:11px 16px;margin:10px 0 16px;color:#a7f3d0;font-weight:700;font-size:.85rem'>"
        "🟢 LIVE EMERGENCY DISPLAY · NO ACTIVE INCIDENTS · HOSPITAL MONITORING MODE</div>",
        unsafe_allow_html=True
    )

# Run coordination pipeline when requested
if st.session_state.get("execute_agents", False):
    st.session_state.execute_agents = False
    incidents = [Emergency(location=e["location"], kind=e["kind"], severity=e["severity"]) for e in st.session_state.emergencies]
    pipeline = []
    detector = EmergencyDetectionAgent()
    blocked, detection_messages = detector.process(incidents)
    pipeline.append(("Emergency Detection Agent", f"Processed {len(incidents)} incident(s); {len(blocked)} high/critical location(s) marked unavailable."))
    assessor = PatientAssessmentAgent()
    patient_records = st.session_state.patients.to_dict("records")
    for p in patient_records:
        p["priority_score"] = assessor.assess(p)
        p["priority_label"] = assessor.category(p)
    pipeline.append(("Patient Assessment Agent", f"Assessed {len(patient_records)} patient profiles and assigned assistance priorities."))
    allocator = StaffResourceAgent()
    allocations = allocator.allocate(patient_records, staff, chairs, stretchers)
    pipeline.append(("Staff & Resource Agent", "Prepared staff, wheelchair and stretcher allocations by assistance priority."))
    router = RoutePlanningAgent()
    planned = []
    for p in patient_records:
        path, cost, note = router.find_route(graph, p["location"], blocked, p["mobility"])
        # Normalise missing paths to an empty list to prevent None iteration crashes.
        safe_path = path or []
        planned.append({**p, "route":safe_path, "cost":cost, "exit":label(safe_path[-1]) if safe_path else "Staff intervention", "resource":allocations[p["id"]], "route_note":note})
    route_count = sum(bool(p["route"]) for p in planned)
    pipeline.append(("Route Planning Agent", f"Calculated available paths for {route_count}/{len(planned)} patients using Dijkstra's algorithm."))
    alerts = AlarmCommunicationAgent().create_alerts(incidents, planned)
    pipeline.append(("Alarm & Communication Agent", f"Generated {len(alerts)} simulated zone and patient messages."))
    monitor_text = MonitoringCoordinationAgent().summarize(incidents, route_count, len(planned))
    pipeline.append(("Monitoring & Coordination Agent", "Compiled incident status, route coverage and coordination summary."))
    st.session_state.results = {"blocked":blocked,"detection":detection_messages,"patients":planned,"alerts":alerts,"monitor":monitor_text,"pipeline":pipeline}
    st.session_state.agent_log = pipeline
    st.session_state.last_run = datetime.now().strftime("%H:%M:%S")
    st.session_state.event_log.insert(0, f"{st.session_state.last_run}  MULTI-AGENT RESPONSE EXECUTED · {route_count}/{len(planned)} routes found")

# Metrics
active = len(st.session_state.emergencies)
patients_total = len(st.session_state.patients)
result = st.session_state.results
routes_found = sum(bool(p.get("route")) for p in result["patients"]) if result else 0
blocked_nodes = {e["location"] for e in st.session_state.emergencies if e["severity"] in ("High","Critical")}
m1,m2,m3,m4,m5 = st.columns(5)
m1.metric("ACTIVE INCIDENTS", active)
m2.metric("PATIENTS MONITORED", patients_total)
m3.metric(
    "ROUTES AVAILABLE",
    f"{routes_found}/{patients_total}" if result else "Pending"
)
m4.metric("AGENT NETWORK", "6 / 6")
m5.metric("LAST COORDINATION", st.session_state.last_run or "Not run")

# Page navigation below the KPI strip
page = st.radio("COMMAND WORKSPACE", ["Dashboard", "Patient Registry", "Agent Coordination", "AI Methods"], horizontal=True, label_visibility="visible")

if page == "Dashboard":
    center, right = st.columns([3.1,1.15], gap="medium")
    with center:
        lefthead, runcol = st.columns([3,1])
        with lefthead:
            st.markdown("### 🗺️ Hospital situation map")
            st.caption("Illustrative three-floor topology · hazard zones and patient evacuation paths")
        with runcol:
            if st.button("▶ COORDINATE AGENTS", type="primary", use_container_width=True):
                st.session_state.execute_agents = True
                st.rerun()

        floor = st.selectbox("Map layer", ["All floors","Ground","First","Second"], label_visibility="collapsed")
        visible = [n for n in node_ids if floor == "All floors" or NODES[n]["floor"] == floor]
        fig = go.Figure()
        # Draw base network edges
        for u,v,d in graph.edges(data=True):
            if floor != "All floors" and (u not in visible or v not in visible):
                continue
            x0,y0 = POSITIONS[u]; x1,y1 = POSITIONS[v]
            is_blocked = u in blocked_nodes or v in blocked_nodes
            fig.add_trace(go.Scatter(x=[x0,x1],y=[y0,y1],mode="lines",
                line=dict(color="#ff536b" if is_blocked else "#425f7e",width=5 if is_blocked else 3,dash="dash" if is_blocked else "solid"),
                hoverinfo="text",text=f"{label(u)} ↔ {label(v)}",showlegend=False))
        # Draw routes from last successful coordination
        route_palette = ["#f8d45b","#51c7f4","#c69aff","#ff9e62","#69e6ae","#f58bc5","#a7e36b","#86a8ff"]
        if result:
            for idx,p in enumerate(result["patients"]):
                route = [n for n in (p.get("route") or []) if n in visible]
                if len(route) > 1:
                    fig.add_trace(go.Scatter(x=[POSITIONS[n][0] for n in route],y=[POSITIONS[n][1] for n in route],mode="lines",
                        line=dict(color=route_palette[idx%len(route_palette)],width=5),opacity=.95,
                        hoverinfo="text",text=f"{p['name']} · evacuation route",showlegend=False))
        node_colors = []
        node_sizes = []
        for n in visible:
            if n in blocked_nodes:
                node_colors.append("#ff526b"); node_sizes.append(29)
            elif NODES[n]["kind"] == "exit":
                node_colors.append("#54a8ff"); node_sizes.append(23)
            elif NODES[n]["kind"] == "icu":
                node_colors.append("#bb91ff"); node_sizes.append(22)
            else:
                node_colors.append("#42d6aa"); node_sizes.append(19)
        fig.add_trace(go.Scatter(x=[POSITIONS[n][0] for n in visible],y=[POSITIONS[n][1] for n in visible],
            mode="markers+text",text=[label(n) for n in visible],textposition="top center",
            textfont=dict(size=11,color="#dceaff"),marker=dict(size=node_sizes,color=node_colors,line=dict(color="#eaf4ff",width=1.5)),
            customdata=[[n,NODES[n]["floor"]] for n in visible],
            hovertemplate="<b>%{text}</b><br>%{customdata[0]} · %{customdata[1]} Floor<extra></extra>",showlegend=False))
        fig.update_layout(height=610,margin=dict(l=10,r=10,t=20,b=10),paper_bgcolor="#0d1a2a",plot_bgcolor="#0d1a2a",
            xaxis=dict(visible=False),yaxis=dict(visible=False,scaleanchor="x",scaleratio=1),
            font=dict(color="#eaf2ff"),showlegend=False)
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        st.markdown("<span class='pill pill-ok'>● SAFE ZONE</span> &nbsp; <span class='pill pill-danger'>▲ ACTIVE HAZARD</span> &nbsp; <span class='pill' style='background:#18395b;color:#8dc8ff'>EXIT</span> &nbsp; <span class='pill' style='background:#34264d;color:#d0b2ff'>ICU</span>",unsafe_allow_html=True)
        if active:
            st.markdown("#### 🚨 Active emergency overview")
            rows = [{"Incident":e["kind"],"Location":label(e["location"]),"Severity":e["severity"],"Reported":e.get("time","—"),"Route impact":"Blocked node" if e["severity"] in ("High","Critical") else "Operator review"} for e in st.session_state.emergencies]
            st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        else:
            st.success("No active emergencies. Hospital simulation is in monitoring mode.")
        if result:
            st.markdown("#### 🧭 Patient-by-patient route guidance")
            st.caption("The table identifies the suggested path for each patient after the latest multi-agent coordination run.")
            for p in result["patients"]:
                path = p.get("route") or []
                route_text = "  →  ".join(label(n) for n in path) if path else "NO AUTOMATIC ROUTE — staff intervention required"
                route_color = "#86efac" if path else "#fda4af"
                st.markdown(
                    f"<div style='background:#10243a;border:1px solid #2c4967;border-radius:10px;"
                    f"padding:10px 13px;margin:7px 0'>"
                    f"<div style='display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap'>"
                    f"<b style='color:#f0f6ff'>{p['name']} · {p['id']}</b>"
                    f"<span style='color:#9db7d2;font-size:.78rem'>Priority: {p['priority_label']} · Destination: {p['exit']}</span></div>"
                    f"<div style='margin-top:6px;color:{route_color};font-size:.84rem;font-weight:700'>{route_text}</div>"
                    f"<div style='margin-top:4px;color:#91a8c2;font-size:.74rem'>Start: {label(p['location'])} · Support: {p['resource']}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            rows=[]
            for p in result["patients"]:
                path = p.get("route") or []
                rows.append({"Patient":p["name"],"Priority":p["priority_label"],"Suggested path":" → ".join(label(n) for n in path) if path else "Manual staff intervention","Exit":p["exit"],"Support":p["resource"]})
            with st.expander("View route summary table", expanded=False):
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        else:
            st.markdown("#### 🧭 Patient route guidance")
            st.info("Run multi-agent coordination to calculate and display the suggested evacuation path for every patient.")

    with right:
        st.markdown("<div class='panel'><div class='panel-title'>🧑‍🚒 RESPONSE TEAM STATUS</div>",unsafe_allow_html=True)
        agents = [
            ("01","Emergency Detection Agent","ACTIVE" if active else "STANDBY"),
            ("02","Patient Assessment Agent","SYNCED" if result else "STANDBY"),
            ("03","Route Planning Agent","PLANNED" if result else "STANDBY"),
            ("04","Staff & Resource Agent","ALLOCATED" if result else "STANDBY"),
            ("05","Alarm & Communication Agent","ALERTING" if result else "STANDBY"),
            ("06","Monitoring & Coordination","MONITORING"),
        ]
        for num,name,state in agents:
            css = "pill-danger" if state=="ACTIVE" else "pill-ok" if state in ("SYNCED","PLANNED","ALLOCATED","ALERTING","MONITORING") else "pill-warn"
            st.markdown(f"<div class='status-row'><span><span style='color:#6fa9d8;font-size:.7rem'>{num}</span> <span style='font-size:.77rem'>{name}</span></span><span class='pill {css}'>{state}</span></div>",unsafe_allow_html=True)
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown("<div class='panel'><div class='panel-title'>🔔 LIVE ALERT FEED</div>",unsafe_allow_html=True)
        if st.session_state.emergencies:
            for e in reversed(st.session_state.emergencies):
                css = "alert-card" if e["severity"] in ("High","Critical") else "alert-card-low"
                st.markdown(f"<div class='{css}'><div style='font-weight:800;color:#ff8796;font-size:.8rem'>▲ {e['severity'].upper()} · {e['kind'].upper()}</div><div style='font-size:.78rem;margin:3px 0'>{label(e['location'])}</div><div class='subtle'>Reported {e.get('time','—')} · {'Route blocked' if e['severity'] in ('High','Critical') else 'Review required'}</div></div>",unsafe_allow_html=True)
        else:
            st.markdown("<div class='subtle'>No active alerts. New incidents will appear here as soon as they are registered.</div>",unsafe_allow_html=True)
        if result:
            st.markdown("<div style='border-top:1px solid #2b425c;margin-top:10px;padding-top:9px;font-weight:700;font-size:.8rem'>LATEST AGENT MESSAGES</div>",unsafe_allow_html=True)
            for a in result["alerts"][:5]:
                st.markdown(f"<div class='subtle' style='padding:5px 0;border-bottom:1px solid #243a52'>• {a}</div>",unsafe_allow_html=True)
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown("<div class='panel'><div class='panel-title'>🤝 AGENT COORDINATION</div>",unsafe_allow_html=True)
        if result:
            for name,msg in result["pipeline"]:
                st.markdown(f"<div class='agent-card'><b style='font-size:.76rem'>{name}</b><div class='subtle'>{msg}</div></div>",unsafe_allow_html=True)
        else:
            st.markdown("<div class='subtle'>Press COORDINATE AGENTS to run the six-agent workflow. Each agent passes its output to the next stage.</div>",unsafe_allow_html=True)
        st.markdown("</div>",unsafe_allow_html=True)

    with st.expander("📜 Incident and system activity history"):
        if st.session_state.event_log:
            for line in st.session_state.event_log[:15]:
                st.write("• " + line)
        else:
            st.caption("No activity recorded in this session.")

elif page == "Patient Registry":
    st.markdown("### 🧑‍🤝‍🧑 Patient registry")
    st.caption("Fictional patient profiles for demonstration only.")
    edited = st.data_editor(st.session_state.patients,use_container_width=True,hide_index=True,num_rows="dynamic",key="patient_editor",
        column_config={
            "id":st.column_config.TextColumn("Patient ID",required=True),
            "name":st.column_config.TextColumn("Patient name",required=True),
            "age_group":st.column_config.SelectboxColumn("Age group",options=["Child","Adult","Elderly"],required=True),
            "mobility":st.column_config.SelectboxColumn("Mobility",options=["Independent","Wheelchair","Bedridden","Critical care"],required=True),
            "medical_dependency":st.column_config.SelectboxColumn("Medical dependency",options=["Low","Medium","High"],required=True),
            "location":st.column_config.SelectboxColumn("Current location",options=node_ids,required=True)})
    if st.button("Save patient changes"):
        st.session_state.patients=edited
        st.session_state.results=None
        st.success("Patient profiles saved. Re-run coordination to refresh the plan.")
    st.caption("Assistance-priority scores are illustrative and are not clinical triage.")

elif page == "Agent Coordination":
    st.markdown("### 🤖 Multi-agent coordination centre")
    descriptions = [
        ("🚨 Emergency Detection Agent","Validates operator-entered incidents and marks high/critical locations unavailable."),
        ("🩺 Patient Assessment Agent","Calculates a transparent assistance-priority score for each fictional patient."),
        ("🧭 Route Planning Agent","Uses Dijkstra's shortest-path algorithm and avoids blocked nodes; accessibility constraints are applied."),
        ("🧑‍⚕️ Staff & Resource Agent","Allocates simulated staff, wheelchairs and stretchers in priority order."),
        ("🔔 Alarm & Communication Agent","Generates zone alerts and patient-specific route/support messages."),
        ("📡 Monitoring & Coordination Agent","Summarises incident count, route coverage and prompts replanning after changes.")
    ]
    for i,(name,desc) in enumerate(descriptions):
        with st.expander(f"{i+1:02d} · {name}",expanded=True):
            st.write(desc)
            if result and i < len(result["pipeline"]):
                st.success(result["pipeline"][i][1])
            else:
                st.info("Awaiting next coordination cycle.")
    if result:
        st.markdown("#### Agent-generated alert messages")
        for msg in result["alerts"]:
            st.warning(msg)

elif page == "AI Methods":
    st.markdown("### 🧠 AI methods and system design")
    st.markdown("""**Multi-agent architecture:** six specialised software agents exchange structured results through a coordinated workflow.

**Emergency detection:** operator-entered simulated incidents are classified by severity. High and Critical locations are excluded from route planning.

**Patient assessment:** a transparent rule-based score estimates assistance needs from age group, mobility and medical dependency. It is not clinical triage.

**Route optimisation:** Dijkstra's algorithm finds the lowest-cost available path on a weighted hospital graph. Mobility-limited profiles cannot use stair edges in this demonstration.

**Resource allocation:** available staff, wheelchairs and stretchers are assigned in descending assistance-priority order.

**Communication and monitoring:** the system generates simulated zone and patient messages, then reports route coverage.""")
    st.info("Safety boundary: no live sensors, CCTV, indoor positioning, medical records, physical alarms, SMS, staff tracking or emergency-service integrations are connected. The map and all operational data are illustrative. Real evacuation must follow the hospital's approved emergency plan and trained staff.")

st.divider()
st.caption("SentinelCare AI · Department of Artificial Intelligence · Research and educational prototype only")