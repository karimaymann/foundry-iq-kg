import streamlit as st
from football_ui import theme
from football_ui.core import TYPE_STYLE

theme.apply("The Recruitment Room", "A transfer-committee knowledge graph, powered by Azure AI Foundry IQ")

st.markdown(
    """
**What is this?** A club's recruitment paperwork — scouting reports, transfer decisions, committee minutes,
squad needs, risk assessments, agent memos and governing principles (80 markdown documents) — is loaded into an
**Azure AI Search / Foundry IQ knowledge base** with a graph-enabled blob knowledge source and an ontology
(8 entity types, 9 relationships). Instead of keyword search, you can ask **multi-hop questions** such as
*"Which players scouted more than twice were rejected under principle RP-02?"* and the graph supplies the answer.
"""
)

c1, c2, c3 = st.columns(3)
c1.markdown('<div class="card"><h4>🎙️ Ask the Gaffer</h4>Natural-language questions against the knowledge base, with the query plan shown.</div>', unsafe_allow_html=True)
c2.markdown('<div class="card"><h4>🕸️ Tactics Board</h4>Interactive graph of players, clubs, agents, decisions and risks.</div>', unsafe_allow_html=True)
c3.markdown('<div class="card"><h4>📊 Analyst Desk</h4>Run GQL (graph queries) directly against the graph index.</div>', unsafe_allow_html=True)

st.subheader("Squad sheet — entity types")
st.markdown(
    '<div class="legend">'
    + "".join(
        f'<span><i class="dot" style="background:{c}"></i>{e} {t}</span>'
        for t, (c, e) in TYPE_STYLE.items()
        if t != "Other"
    )
    + "</div>",
    unsafe_allow_html=True,
)
st.caption("Configure `.env` (see `.env.example`) and sign in with `az login` to connect.")
