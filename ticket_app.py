import streamlit as st
import uuid
from datetime import datetime
import pandas as pd

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TicketDesk",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

/* Root palette */
:root {
    --bg:        #0d0f14;
    --surface:   #161a22;
    --border:    #252b38;
    --accent:    #4fffb0;
    --accent2:   #ff6b6b;
    --accent3:   #ffd93d;
    --text:      #e8eaf0;
    --muted:     #6b7280;
    --radius:    10px;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}

h1, h2, h3 { font-family: 'Space Mono', monospace; }

/* Metric cards */
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem 1.5rem;
    text-align: center;
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 2.4rem;
    font-weight: 700;
    line-height: 1;
}
.metric-label {
    color: var(--muted);
    font-size: 0.8rem;
    letter-spacing: .08em;
    text-transform: uppercase;
    margin-top: .4rem;
}

/* Ticket card */
.ticket-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.25rem;
    margin-bottom: .75rem;
    transition: border-color .2s;
}
.ticket-card:hover { border-color: var(--accent); }

/* Status badges */
.badge {
    display: inline-block;
    padding: .2rem .7rem;
    border-radius: 50px;
    font-size: .72rem;
    font-weight: 600;
    letter-spacing: .06em;
    text-transform: uppercase;
}
.badge-open      { background: #1a3a2a; color: var(--accent); }
.badge-progress  { background: #2a2a1a; color: var(--accent3); }
.badge-resolved  { background: #1a2a3a; color: #60a5fa; }
.badge-closed    { background: #2a1a1a; color: var(--accent2); }

/* Priority dots */
.prio { display: inline-block; width:8px; height:8px; border-radius:50%; margin-right:.4rem; }
.prio-low      { background:#6b7280; }
.prio-medium   { background:var(--accent3); }
.prio-high     { background:#f97316; }
.prio-critical { background:var(--accent2); }

/* Ticket ID chip */
.tid {
    font-family: 'Space Mono', monospace;
    font-size: .72rem;
    color: var(--accent);
    opacity: .8;
}

/* Form tweaks */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] div {
    background: var(--bg) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: var(--radius) !important;
}

/* Buttons */
[data-testid="stButton"] > button {
    background: var(--accent) !important;
    color: #000 !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: var(--radius) !important;
    font-family: 'Space Mono', monospace !important;
    letter-spacing: .04em !important;
}
[data-testid="stButton"] > button:hover {
    opacity: .85 !important;
}

/* Section divider */
.section-title {
    font-family: 'Space Mono', monospace;
    font-size: .75rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted);
    border-bottom: 1px solid var(--border);
    padding-bottom: .4rem;
    margin: 1.5rem 0 1rem;
}

/* Toast-style notice */
.toast {
    background: #1a3a2a;
    border: 1px solid var(--accent);
    border-radius: var(--radius);
    padding: .75rem 1rem;
    color: var(--accent);
    font-size: .88rem;
    margin-bottom: 1rem;
}
[data-testid="stSidebar"] * {
    color: #ffffff !important;
}
div[data-testid="stHorizontalBlock"] { gap: .75rem; }
</style>
""", unsafe_allow_html=True)


# ── Session state initialisation ──────────────────────────────────────────────
if "tickets" not in st.session_state:
    st.session_state.tickets = []

if "success_msg" not in st.session_state:
    st.session_state.success_msg = ""


# ── Helpers ───────────────────────────────────────────────────────────────────
STATUS_ORDER = ["Open", "In Progress", "Resolved", "Closed"]
PRIORITY_ORDER = ["Low", "Medium", "High", "Critical"]
CATEGORIES = ["Bug", "Feature Request", "Support", "Billing", "Performance", "Security", "Other"]

STATUS_BADGE = {
    "Open":        "badge-open",
    "In Progress": "badge-progress",
    "Resolved":    "badge-resolved",
    "Closed":      "badge-closed",
}
PRIO_DOT = {
    "Low":      "prio-low",
    "Medium":   "prio-medium",
    "High":     "prio-high",
    "Critical": "prio-critical",
}

def create_ticket(title, description, priority, category, assignee):
    tid = "TKT-" + str(uuid.uuid4())[:6].upper()
    st.session_state.tickets.insert(0, {
        "id":          tid,
        "title":       title,
        "description": description,
        "priority":    priority,
        "category":    category,
        "assignee":    assignee or "Unassigned",
        "status":      "Open",
        "created":     datetime.now().strftime("%Y-%m-%d %H:%M"),
        "updated":     datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    return tid

def update_status(tid, new_status):
    for t in st.session_state.tickets:
        if t["id"] == tid:
            t["status"]  = new_status
            t["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            break

def ticket_card_html(t):
    badge_cls = STATUS_BADGE.get(t["status"], "badge-open")
    prio_cls  = PRIO_DOT.get(t["priority"], "prio-low")
    return f"""
    <div class="ticket-card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;">
        <div>
          <span class="tid">{t['id']}</span>
          <span style="margin-left:.6rem;font-size:.72rem;color:var(--muted);">· {t['category']}</span>
        </div>
        <span class="badge {badge_cls}">{t['status']}</span>
      </div>
      <div style="font-size:1rem;font-weight:600;margin:.4rem 0 .25rem;">{t['title']}</div>
      <div style="font-size:.82rem;color:var(--muted);margin-bottom:.6rem;">{t['description'][:120]}{'…' if len(t['description'])>120 else ''}</div>
      <div style="display:flex;gap:1.2rem;font-size:.76rem;color:var(--muted);flex-wrap:wrap;">
        <span><span class="prio {prio_cls}"></span>{t['priority']}</span>
        <span>👤 {t['assignee']}</span>
        <span>🕐 {t['created']}</span>
        <span>✏️ {t['updated']}</span>
      </div>
    </div>
    """


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎫 TicketDesk")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["📋 Dashboard", "➕ Create Ticket", "🔍 Search & Filter"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    # Quick stats
    total    = len(st.session_state.tickets)
    open_c   = sum(1 for t in st.session_state.tickets if t["status"] == "Open")
    prog_c   = sum(1 for t in st.session_state.tickets if t["status"] == "In Progress")
    res_c    = sum(1 for t in st.session_state.tickets if t["status"] == "Resolved")
    crit_c   = sum(1 for t in st.session_state.tickets if t["priority"] == "Critical")

    st.markdown(f"""
    <div style="font-size:.8rem;color:var(--muted);letter-spacing:.08em;text-transform:uppercase;margin-bottom:.8rem;">Quick Stats</div>
    <div style="display:flex;flex-direction:column;gap:.5rem;font-size:.88rem;">
      <div>📌 Total &nbsp;&nbsp;<strong style="float:right">{total}</strong></div>
      <div>🟢 Open &nbsp;&nbsp;<strong style="float:right">{open_c}</strong></div>
      <div>🟡 In Progress &nbsp;<strong style="float:right">{prog_c}</strong></div>
      <div>🔵 Resolved &nbsp;<strong style="float:right">{res_c}</strong></div>
      <div>🔴 Critical &nbsp;<strong style="float:right">{crit_c}</strong></div>
    </div>
    """, unsafe_allow_html=True)


# ── Page: Create Ticket ───────────────────────────────────────────────────────
if page == "➕ Create Ticket":
    st.markdown("# ➕ Create Ticket")
    st.markdown('<div class="section-title">Ticket Details</div>', unsafe_allow_html=True)

    with st.form("create_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            title = st.text_input("Title *", placeholder="Short, descriptive title…")
        with col2:
            category = st.selectbox("Category", CATEGORIES)

        description = st.text_area(
            "Description *",
            placeholder="Describe the issue or request in detail…",
            height=120,
        )

        col3, col4 = st.columns(2)
        with col3:
            priority = st.selectbox("Priority", PRIORITY_ORDER, index=1)
        with col4:
            assignee = st.text_input("Assignee", placeholder="e.g. Jane Doe")

        submitted = st.form_submit_button("🚀 Submit Ticket", use_container_width=True)

        if submitted:
            if not title.strip():
                st.error("Title is required.")
            elif not description.strip():
                st.error("Description is required.")
            else:
                tid = create_ticket(title.strip(), description.strip(), priority, category, assignee.strip())
                st.session_state.success_msg = tid
                st.rerun()

    if st.session_state.success_msg:
        st.markdown(f'<div class="toast">✅ Ticket <strong>{st.session_state.success_msg}</strong> created successfully!</div>', unsafe_allow_html=True)
        st.session_state.success_msg = ""


# ── Page: Dashboard ───────────────────────────────────────────────────────────
elif page == "📋 Dashboard":
    st.markdown("# 📋 Dashboard")

    # Metric row
    cols = st.columns(4)
    metrics = [
        (total,  "Total Tickets",   "#e8eaf0"),
        (open_c, "Open",            "#4fffb0"),
        (prog_c, "In Progress",     "#ffd93d"),
        (crit_c, "Critical",        "#ff6b6b"),
    ]
    for col, (val, label, color) in zip(cols, metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
              <div class="metric-value" style="color:{color}">{val}</div>
              <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">All Tickets</div>', unsafe_allow_html=True)

    if not st.session_state.tickets:
        st.info("No tickets yet. Create your first one from the sidebar!")
    else:
        for t in st.session_state.tickets:
            st.markdown(ticket_card_html(t), unsafe_allow_html=True)

            # Inline status updater
            with st.expander(f"Update status — {t['id']}", expanded=False):
                c1, c2 = st.columns([3, 1])
                with c1:
                    new_status = st.selectbox(
                        "New status",
                        STATUS_ORDER,
                        index=STATUS_ORDER.index(t["status"]),
                        key=f"sel_{t['id']}",
                        label_visibility="collapsed",
                    )
                with c2:
                    if st.button("Update", key=f"btn_{t['id']}", use_container_width=True):
                        update_status(t["id"], new_status)
                        st.rerun()


# ── Page: Search & Filter ─────────────────────────────────────────────────────
elif page == "🔍 Search & Filter":
    st.markdown("# 🔍 Search & Filter")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        query = st.text_input("Search", placeholder="Keyword in title or description…")
    with col_b:
        filter_status = st.multiselect("Status", STATUS_ORDER, default=STATUS_ORDER)
    with col_c:
        filter_prio = st.multiselect("Priority", PRIORITY_ORDER, default=PRIORITY_ORDER)

    results = [
        t for t in st.session_state.tickets
        if t["status"] in filter_status
        and t["priority"] in filter_prio
        and (not query or query.lower() in t["title"].lower() or query.lower() in t["description"].lower())
    ]

    st.markdown(f'<div class="section-title">{len(results)} ticket(s) found</div>', unsafe_allow_html=True)

    if not results:
        st.info("No tickets match the current filters.")
    else:
        # Export option
        df = pd.DataFrame([{k: v for k, v in t.items()} for t in results])
        st.download_button(
            "⬇️ Export CSV",
            data=df.to_csv(index=False).encode(),
            file_name="tickets_export.csv",
            mime="text/csv",
        )

        for t in results:
            st.markdown(ticket_card_html(t), unsafe_allow_html=True)

            with st.expander(f"Update status — {t['id']}", expanded=False):
                c1, c2 = st.columns([3, 1])
                with c1:
                    new_status = st.selectbox(
                        "New status",
                        STATUS_ORDER,
                        index=STATUS_ORDER.index(t["status"]),
                        key=f"sf_sel_{t['id']}",
                        label_visibility="collapsed",
                    )
                with c2:
                    if st.button("Update", key=f"sf_btn_{t['id']}", use_container_width=True):
                        update_status(t["id"], new_status)
                        st.rerun()
