import streamlit as st

st.set_page_config(page_title="The Recruitment Room", page_icon="⚽", layout="wide")

pg = st.navigation(
    [
        st.Page("views/home.py", title="Club HQ", icon="🏠", default=True),
        st.Page("views/ask.py", title="Ask the Gaffer", icon="🎙️"),
        st.Page("views/graph.py", title="Tactics Board (Graph)", icon="🕸️"),
        st.Page("views/gql.py", title="Analyst Desk (GQL)", icon="📊"),
    ]
)
pg.run()
