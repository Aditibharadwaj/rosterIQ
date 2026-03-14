#!/usr/bin/env python
# coding: utf-8
"""
RosterIQ — Streamlit Frontend
Run with:  streamlit run app/main.py
"""
from dotenv import load_dotenv
load_dotenv()

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
from datetime import datetime

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="RosterIQ",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS — dark clinical aesthetic ─────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root tokens ── */
:root {
    --bg:        #0A0E1A;
    --surface:   #111827;
    --surface2:  #1A2235;
    --border:    #1E2D45;
    --primary:   #00D4FF;
    --success:   #00E096;
    --warning:   #FFB800;
    --danger:    #FF4B6E;
    --text:      #E2E8F0;
    --muted:     #64748B;
    --font:      'Space Grotesk', sans-serif;
    --mono:      'JetBrains Mono', monospace;
}

/* ── Global reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: var(--font) !important;
}
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

/* ── Headings ── */
h1, h2, h3 { font-family: var(--font) !important; color: var(--text) !important; }

/* ── Chat messages ── */
.chat-bubble-user {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--primary);
    border-radius: 0 12px 12px 12px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 0.95rem;
    color: var(--text);
}
.chat-bubble-agent {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--success);
    border-radius: 0 12px 12px 12px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 0.92rem;
    color: var(--text);
    white-space: pre-wrap;
    font-family: var(--font);
}
.chat-meta {
    font-size: 0.72rem;
    color: var(--muted);
    font-family: var(--mono);
    margin-bottom: 4px;
}

/* ── KPI cards ── */
.kpi-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
}
.kpi-value {
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 4px;
}
.kpi-label {
    font-size: 0.78rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-family: var(--mono);
}
.kpi-primary  { color: var(--primary); }
.kpi-danger   { color: var(--danger);  }
.kpi-warning  { color: var(--warning); }
.kpi-success  { color: var(--success); }

/* ── Quick-action pill buttons ── */
.stButton > button {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: var(--font) !important;
    font-size: 0.82rem !important;
    padding: 6px 14px !important;
    transition: border-color 0.2s, background 0.2s !important;
}
.stButton > button:hover {
    border-color: var(--primary) !important;
    background: rgba(0,212,255,0.07) !important;
}

/* ── Input box ── */
.stTextInput > div > div > input, .stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: var(--font) !important;
}
.stTextInput > div > div > input:focus, .stTextArea textarea:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}

/* ── Selectbox / tabs ── */
.stSelectbox > div > div { background: var(--surface2) !important; color: var(--text) !important; }
.stTabs [data-baseweb="tab-list"] { background: transparent !important; gap: 4px; }
.stTabs [data-baseweb="tab"] {
    background: var(--surface2) !important;
    color: var(--muted) !important;
    border-radius: 8px 8px 0 0 !important;
    border: 1px solid var(--border) !important;
    border-bottom: none !important;
    padding: 8px 20px !important;
    font-family: var(--font) !important;
}
.stTabs [aria-selected="true"] {
    background: var(--surface) !important;
    color: var(--primary) !important;
    border-color: var(--primary) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Memory pill ── */
.memory-pill {
    display: inline-block;
    background: rgba(0,212,255,0.1);
    border: 1px solid rgba(0,212,255,0.3);
    color: var(--primary);
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.72rem;
    font-family: var(--mono);
    margin: 2px;
}

/* ── Sidebar nav items ── */
.nav-item {
    padding: 8px 12px;
    border-radius: 8px;
    cursor: pointer;
    margin-bottom: 2px;
    font-size: 0.88rem;
    border: 1px solid transparent;
    transition: all 0.2s;
}
.nav-item:hover { border-color: var(--border); background: var(--surface2); }
.nav-active { background: rgba(0,212,255,0.1) !important; border-color: rgba(0,212,255,0.3) !important; color: var(--primary) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ── Lazy imports (avoid crashing if data CSVs not present yet) ───────────────
@st.cache_resource(show_spinner=False)
def load_agent():
    from agent.agent import agent
    return agent

@st.cache_resource(show_spinner=False)
def load_data():
    from config import ROSTER_DATA_PATH, MARKET_DATA_PATH
    roster = pd.read_csv(ROSTER_DATA_PATH)
    market = pd.read_csv(MARKET_DATA_PATH)
    return roster, market

@st.cache_resource(show_spinner=False)
def load_viz():
    from tools.visualization_tools import (
        plot_market_trend, plot_stuck_ro_tracker, plot_duration_anomaly,
        plot_health_heatmap, plot_retry_lift, plot_state_overview,
    )
    return {
        "market":    plot_market_trend,
        "stuck":     plot_stuck_ro_tracker,
        "anomaly":   plot_duration_anomaly,
        "heatmap":   plot_health_heatmap,
        "retry":     plot_retry_lift,
        "overview":  plot_state_overview,
    }

def load_memory_history():
    try:
        from memory.episodic_memory import retrieve_all_history
        return retrieve_all_history(limit=30)
    except Exception:
        return []

def load_procedures():
    try:
        from memory.procedural_memory import list_procedures
        return list_procedures()
    except Exception:
        return {}


# ── Session state init ────────────────────────────────────────────────────────
if "messages"  not in st.session_state: st.session_state.messages  = []
if "page"      not in st.session_state: st.session_state.page      = "Chat"
if "last_figs" not in st.session_state: st.session_state.last_figs = []


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 24px'>
        <div style='font-size:1.5rem;font-weight:700;color:#00D4FF;letter-spacing:-0.02em'>
            🏥 RosterIQ
        </div>
        <div style='font-size:0.75rem;color:#64748B;font-family:JetBrains Mono,monospace;margin-top:2px'>
            Provider Roster Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    pages = ["💬 Chat", "📊 Dashboard", "🗺️ Visualizations", "🧠 Memory", "📋 Procedures"]
    page_labels = [p.split(" ", 1)[1] for p in pages]
    icons       = [p.split(" ", 1)[0] for p in pages]

    for i, (icon, label) in enumerate(zip(icons, page_labels)):
        is_active = st.session_state.page == label
        css = "nav-item nav-active" if is_active else "nav-item"
        if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
            st.session_state.page = label
            st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    # Quick actions
    st.markdown("<div style='font-size:0.72rem;color:#64748B;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;font-family:JetBrains Mono,monospace'>Quick Actions</div>", unsafe_allow_html=True)

    quick_queries = [
        ("🔴 Stuck ROs",           "Show me all stuck roster operations"),
        ("📈 Market Health TX",    "Generate pipeline health report for TX"),
        ("🔄 Retry Analysis",      "Run retry effectiveness analysis"),
        ("⚠️ Duration Anomalies",  "Detect pipeline stage duration anomalies"),
        ("🌐 CMS Rules",           "Search for latest CMS provider roster compliance requirements"),
    ]
    for label, query in quick_queries:
        if st.button(label, key=f"quick_{label}", use_container_width=True):
            st.session_state.page = "Chat"
            st.session_state._pending_query = query
            st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    try:
        roster_df, market_df = load_data()
        total_ros  = len(roster_df)
        stuck_ct   = int(roster_df["IS_STUCK"].sum())
        failed_ct  = int(roster_df["IS_FAILED"].sum())
        avg_scs    = market_df["SCS_PERCENT"].mean()
        st.markdown(f"""
        <div style='font-size:0.72rem;color:#64748B;font-family:JetBrains Mono,monospace;margin-bottom:8px;text-transform:uppercase;letter-spacing:.08em'>Live Stats</div>
        <div style='font-size:0.82rem;line-height:2'>
            <span style='color:#64748B'>Total ROs </span><span style='color:#E2E8F0;float:right'>{total_ros:,}</span><br>
            <span style='color:#64748B'>Stuck     </span><span style='color:#FF4B6E;float:right'>{stuck_ct}</span><br>
            <span style='color:#64748B'>Failed    </span><span style='color:#FFB800;float:right'>{failed_ct}</span><br>
            <span style='color:#64748B'>Avg SCS%  </span><span style='color:#00E096;float:right'>{avg_scs:.1f}%</span>
        </div>
        """, unsafe_allow_html=True)
    except Exception:
        st.markdown("<small style='color:#64748B'>Load data CSVs to see stats.</small>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Chat
# ══════════════════════════════════════════════════════════════════════════════
def render_chat():
    st.markdown("## 💬 Agent Chat")
    st.markdown("<div style='color:#64748B;font-size:0.88rem;margin-bottom:24px'>Ask anything about your roster pipeline, market health, or compliance context.</div>", unsafe_allow_html=True)

    # Render existing messages
    for msg in st.session_state.messages:
        role = msg["role"]
        text = msg["content"]
        ts   = msg.get("ts", "")
        if role == "user":
            st.markdown(f"<div class='chat-meta'>🧑 You · {ts}</div><div class='chat-bubble-user'>{text}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-meta'>🤖 RosterIQ · {ts}</div><div class='chat-bubble-agent'>{text}</div>", unsafe_allow_html=True)
            # Show charts generated during this turn
            for fig in msg.get("figs", []):
                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True)

    # Handle pending quick-action query
    pending = st.session_state.pop("_pending_query", None)

    # Input row
    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_input = st.text_input(
            label="query",
            label_visibility="collapsed",
            placeholder="e.g. 'Show stuck ROs in CA' or 'What does DART_GENERATION mean?'",
            key="chat_input",
            value=pending or "",
        )
    with col_btn:
        send = st.button("Send →", use_container_width=True, type="primary")

    query = user_input.strip() if (send or pending) else ""

    if query:
        ts_now = datetime.now().strftime("%H:%M:%S")
        st.session_state.messages.append({"role":"user","content":query,"ts":ts_now})

        with st.spinner("RosterIQ is thinking…"):
            try:
                ag = load_agent()
                result = ag.run(query)
            except Exception as e:
                result = f"⚠️ Agent error: {e}"

        # Detect if a visualization was implicitly requested and attach
        figs = []
        viz = load_viz()
        ql = query.lower()
        if any(w in ql for w in ["market trend","scs","success rate","plot market"]):
            # Try to extract state code
            import re
            states = re.findall(r'\b[A-Z]{2}\b', query.upper())
            state = states[0] if states else "TX"
            fig, _ = viz["market"](state)
            if fig: figs.append(fig)
        if any(w in ql for w in ["stuck","tracker","stuck ro"]):
            fig, _ = viz["stuck"]()
            if fig: figs.append(fig)
        if any(w in ql for w in ["duration","anomaly","slow stage"]):
            fig, _ = viz["anomaly"]()
            if fig: figs.append(fig)
        if any(w in ql for w in ["heatmap","health flag","stage health"]):
            fig, _ = viz["heatmap"]()
            if fig: figs.append(fig)
        if any(w in ql for w in ["retry lift","retry chart","reprocess"]):
            fig, _ = viz["retry"]()
            if fig: figs.append(fig)
        if any(w in ql for w in ["state overview","state bubble","all states"]):
            fig, _ = viz["overview"]()
            if fig: figs.append(fig)

        st.session_state.messages.append({
            "role":"assistant","content":result,"ts":datetime.now().strftime("%H:%M:%S"),"figs":figs
        })
        st.rerun()

    # Clear button
    if st.session_state.messages:
        if st.button("🗑 Clear conversation", key="clear_chat"):
            st.session_state.messages = []
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Dashboard
# ══════════════════════════════════════════════════════════════════════════════
def render_dashboard():
    st.markdown("## 📊 Operations Dashboard")

    try:
        roster_df, market_df = load_data()
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return

    # ── KPI row ───────────────────────────────────────────────────────────────
    total  = len(roster_df)
    stuck  = int(roster_df["IS_STUCK"].sum())
    failed = int(roster_df["IS_FAILED"].sum())
    avg_s  = market_df["SCS_PERCENT"].mean()
    active_markets = market_df["MARKET"].nunique()

    kpis = [
        ("Total ROs",       f"{total:,}", "kpi-primary"),
        ("Stuck",           str(stuck),   "kpi-danger"),
        ("Failed",          str(failed),  "kpi-warning"),
        ("Avg SCS%",        f"{avg_s:.1f}%", "kpi-success"),
        ("Active Markets",  str(active_markets), "kpi-primary"),
    ]
    cols = st.columns(5)
    for col, (label, value, css) in zip(cols, kpis):
        with col:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-value {css}'>{value}</div>
                <div class='kpi-label'>{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts row ────────────────────────────────────────────────────────────
    viz = load_viz()
    c1, c2 = st.columns(2)

    with c1:
        fig, _ = viz["overview"]()
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig, _ = viz["retry"]()
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig, _ = viz["anomaly"]()
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig, _ = viz["stuck"]()
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    # ── Stage health table ────────────────────────────────────────────────────
    st.markdown("### Pipeline Stage Health Distribution")
    health_cols = [c for c in roster_df.columns if c.endswith("_HEALTH")]
    if health_cols:
        counts = {}
        for col in health_cols:
            vc = roster_df[col].value_counts()
            counts[col.replace("_HEALTH","").replace("_"," ").title()] = {
                "🟢 Green":  int(vc.get("Green",  0)),
                "🟡 Yellow": int(vc.get("Yellow", 0)),
                "🔴 Red":    int(vc.get("Red",    0)),
            }
        st.dataframe(pd.DataFrame(counts).T, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Visualizations
# ══════════════════════════════════════════════════════════════════════════════
def render_visualizations():
    st.markdown("## 🗺️ Visualizations")
    viz = load_viz()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Market Trend", "Stuck Tracker", "Duration Anomaly", "Health Heatmap", "Retry Lift"
    ])

    with tab1:
        try:
            roster_df, market_df = load_data()
            markets = sorted(market_df["MARKET"].dropna().unique().tolist())
        except Exception:
            markets = ["TX"]
        state = st.selectbox("Select Market", markets, key="viz_market")
        if st.button("Generate Chart", key="btn_market"):
            fig, msg = viz["market"](state)
            if fig: st.plotly_chart(fig, use_container_width=True)
            else:   st.warning(msg)

    with tab2:
        if st.button("Generate Chart", key="btn_stuck"):
            fig, msg = viz["stuck"]()
            if fig: st.plotly_chart(fig, use_container_width=True)
            else:   st.warning(msg)

    with tab3:
        if st.button("Generate Chart", key="btn_anomaly"):
            fig, msg = viz["anomaly"]()
            if fig: st.plotly_chart(fig, use_container_width=True)
            else:   st.warning(msg)

    with tab4:
        if st.button("Generate Chart", key="btn_heatmap"):
            fig, msg = viz["heatmap"]()
            if fig: st.plotly_chart(fig, use_container_width=True)
            else:   st.warning(msg)

    with tab5:
        if st.button("Generate Chart", key="btn_retry"):
            fig, msg = viz["retry"]()
            if fig: st.plotly_chart(fig, use_container_width=True)
            else:   st.warning(msg)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Memory
# ══════════════════════════════════════════════════════════════════════════════
def render_memory():
    st.markdown("## 🧠 Memory Store")

    mtab1, mtab2, mtab3 = st.tabs(["📼 Episodic", "🧬 Semantic", "⚙️ Procedural"])

    with mtab1:
        st.markdown("### Past Interactions (Episodic Memory)")
        st.caption("Persisted in ChromaDB — survives session restarts.")
        history = load_memory_history()
        if not history:
            st.info("No episodic memory yet. Start chatting to build history.")
        else:
            for meta, doc in reversed(history):
                ts    = meta.get("timestamp","")[:19].replace("T"," ")
                query = meta.get("query","")
                with st.expander(f"🕐 {ts}  —  {query[:80]}"):
                    st.markdown(f"**Query:** {query}")
                    st.markdown(f"**Response:**\n\n{doc[:600]}{'…' if len(doc) > 600 else ''}")

    with mtab2:
        st.markdown("### Pipeline Domain Knowledge (Semantic Memory)")
        try:
            from memory.semantic_memory import get_all_terms, explain_term
            terms = get_all_terms()
            st.markdown(f"**{len(terms)} terms** indexed in the domain knowledge base.")
            search_term = st.text_input("Search a term", placeholder="e.g. DART_GENERATION, IS_STUCK, Red")
            if search_term:
                result = explain_term(search_term)
                st.markdown(f"""
                <div class='chat-bubble-agent'>{result}</div>
                """, unsafe_allow_html=True)
            st.markdown("#### All Terms")
            for t in terms:
                st.markdown(f"<span class='memory-pill'>{t}</span>", unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Could not load semantic memory: {e}")

    with mtab3:
        st.markdown("### Diagnostic Procedures (Procedural Memory)")
        procs = load_procedures()
        if not procs:
            st.info("No procedures loaded.")
        else:
            for name, desc in procs.items():
                try:
                    from memory.procedural_memory import get_procedure
                    proc = get_procedure(name)
                    with st.expander(f"🔧 `{name}`"):
                        st.markdown(f"**Description:** {desc}")
                        if isinstance(proc, dict) and "steps" in proc:
                            st.markdown("**Steps:**")
                            for i, step in enumerate(proc["steps"], 1):
                                st.markdown(f"{i}. {step}")
                except Exception:
                    st.markdown(f"- `{name}`: {desc}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Procedures
# ══════════════════════════════════════════════════════════════════════════════
def render_procedures():
    st.markdown("## 📋 Run Diagnostic Procedures")
    st.markdown("<div style='color:#64748B;font-size:0.88rem;margin-bottom:24px'>Execute stored diagnostic workflows directly without the chat interface.</div>", unsafe_allow_html=True)

    try:
        from tools.procedural_tools import (
            triage_stuck_ros, market_health_report, retry_effectiveness_analysis
        )
        from tools.data_tools import detect_stage_duration_anomalies
    except Exception as e:
        st.error(f"Could not load procedural tools: {e}")
        return

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🔴 Triage Stuck ROs")
        st.caption("Find all stuck roster operations and rank by severity.")
        if st.button("Run Triage", key="run_triage", use_container_width=True):
            with st.spinner("Running triage…"):
                result = triage_stuck_ros()
            st.code(result, language="text")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📊 Market Health Report")
        st.caption("Correlate pipeline health with market SCS_PERCENT.")
        try:
            _, market_df = load_data()
            markets = sorted(market_df["MARKET"].dropna().unique().tolist())
        except Exception:
            markets = ["TX"]
        state = st.selectbox("Select State", markets, key="proc_state")
        if st.button("Run Report", key="run_market", use_container_width=True):
            with st.spinner("Generating report…"):
                result = market_health_report(state)
            st.code(result, language="text")

    with col2:
        st.markdown("### 🔄 Retry Effectiveness")
        st.caption("Determine whether reprocessing is recovering transactions.")
        if st.button("Run Analysis", key="run_retry", use_container_width=True):
            with st.spinner("Analyzing retries…"):
                result = retry_effectiveness_analysis()
            st.code(result, language="text")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### ⚠️ Duration Anomaly Scan")
        st.caption("Flag stages with duration > 2× historical average.")
        multiplier = st.slider("Anomaly multiplier", 1.5, 5.0, 2.0, 0.5, key="multiplier")
        if st.button("Run Scan", key="run_anomaly", use_container_width=True):
            with st.spinner("Scanning anomalies…"):
                result = detect_stage_duration_anomalies(multiplier)
            if isinstance(result, str):
                st.info(result)
            else:
                st.dataframe(result, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# Router
# ══════════════════════════════════════════════════════════════════════════════
page = st.session_state.page

if   page == "Chat":          render_chat()
elif page == "Dashboard":     render_dashboard()
elif page == "Visualizations":render_visualizations()
elif page == "Memory":        render_memory()
elif page == "Procedures":    render_procedures()
else:                         render_chat()
