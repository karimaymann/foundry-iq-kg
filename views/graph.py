import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

from football_ui import theme
from football_ui.core import PREDICATE_TYPES, TYPE_STYLE, fetch_edges

theme.apply("Tactics Board", "The recruitment knowledge graph — drag, zoom and hover", "🕸️")
if not theme.require_config():
    st.stop()

try:
    rows = fetch_edges()
except Exception as e:
    st.error(f"🟥 Could not fetch the graph: {e}")
    st.stop()

# Normalise edges and infer node types from the ontology predicates
edges, node_type = [], {}
for r in rows:
    s, p, t = r.get("source"), r.get("predicate", ""), r.get("target")
    if not s or not t:
        continue
    st_, tt = PREDICATE_TYPES.get(p, ("Other", "Other"))
    st_ = r.get("source_type") or st_
    tt = r.get("target_type") or tt
    node_type.setdefault(s, st_)
    node_type.setdefault(t, tt)
    if node_type[s] == "Other":
        node_type[s] = st_
    if node_type[t] == "Other":
        node_type[t] = tt
    edges.append((s, p, t))

with st.sidebar:
    st.markdown("### 🧩 Formation")
    types = sorted(set(node_type.values()))
    sel_types = st.multiselect("Entity types", types, default=types)
    preds = sorted({p for _, p, _ in edges})
    sel_preds = st.multiselect("Relationships", preds, default=preds)
    focus = st.selectbox("Focus on (1-hop neighbourhood)", ["— whole pitch —"] + sorted(node_type))
    height = st.slider("Pitch height", 500, 1100, 750, 50)
    physics = st.toggle("Physics", True)
    if st.button("🔄 Refresh data"):
        fetch_edges.clear()
        st.rerun()

sel = [(s, p, t) for s, p, t in edges if p in sel_preds and node_type[s] in sel_types and node_type[t] in sel_types]
if focus != "— whole pitch —":
    sel = [(s, p, t) for s, p, t in sel if focus in (s, t)]

net = Network(height=f"{height}px", width="100%", bgcolor="#0b3a1c", font_color="#f8fafc",
              directed=True, cdn_resources="remote")
net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=140)
if not physics:
    net.toggle_physics(False)

seen = set()
def add(name):
    if name in seen:
        return
    seen.add(name)
    ty = node_type[name]
    color = TYPE_STYLE.get(ty, TYPE_STYLE["Other"])[0]
    big = ty in ("Player", "Agent", "Club", "Principle")
    net.add_node(name, label=name, title=f"{ty}: {name}", color=color,
                 size=(34 if name == focus else 24) if big else 16,
                 shape="dot", borderWidth=3 if name == focus else 1)

for s, p, t in sel:
    add(s); add(t)
    color = {"approvesSigningOf": "#22c55e", "rejectsSigningOf": "#ef4444"}.get(p, "#94a3b8")
    net.add_edge(s, t, label=p, color=color, width=2 if color != "#94a3b8" else 1,
                 font={"size": 10, "color": "#e2e8f0", "strokeWidth": 0})

c1, c2, c3 = st.columns(3)
c1.metric("Nodes on pitch", len(seen))
c2.metric("Passes (edges)", len(sel))
c3.metric("Edges fetched", len(edges))
st.markdown(
    '<div class="legend">'
    + "".join(f'<span><i class="dot" style="background:{TYPE_STYLE[t][0]}"></i>{TYPE_STYLE[t][1]} {t}</span>'
              for t in types if t in TYPE_STYLE)
    + '<span style="color:#22c55e">━ approves</span><span style="color:#ef4444">━ rejects</span></div>',
    unsafe_allow_html=True,
)
if sel:
    components.html(net.generate_html(), height=height + 20, scrolling=False)
else:
    st.warning("No edges match the current filters.")
