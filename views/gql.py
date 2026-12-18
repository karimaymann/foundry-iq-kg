import pandas as pd
import streamlit as st
from football_ui import theme
from football_ui.core import run_gql

theme.apply("Analyst Desk", "Run GQL graph queries straight against the graph index", "📊")
if not theme.require_config():
    st.stop()

PRESETS = {
    "Scouting reports per player": """MATCH (r:ScoutingReport)-[e]->(p:Player)
WHERE e.predicate = 'assesses'
RETURN p.name AS player, count(DISTINCT r) AS report_count
GROUP BY p.name
ORDER BY report_count DESC""",
    "All edges": """MATCH (a)-[e]->(b)
RETURN a.name AS source, e.predicate AS predicate, b.name AS target
LIMIT 200""",
}
choice = st.selectbox("Set-piece library", list(PRESETS))
gql = st.text_area("GQL", PRESETS[choice], height=180, key=f"gql_{choice}")
if st.button("⚽ Kick off", type="primary"):
    try:
        rows = run_gql(gql)
        st.success(f"{len(rows)} rows")
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    except Exception as e:
        st.error(f"🟥 {e}")
