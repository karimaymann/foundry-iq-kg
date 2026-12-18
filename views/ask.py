import streamlit as st
from football_ui import theme
from football_ui.core import ask_kb

theme.apply("Ask the Gaffer", "Press-conference style Q&A over the recruitment knowledge base", "🎙️")
if not theme.require_config():
    st.stop()

PRESETS = [
    "Which players scouted more than twice were rejected because of principle RP-02?",
    "Which agent represents players we've targeted at three or more different clubs?",
    "Which squad needs are still unfilled after the summer window?",
    "Trace why we signed Mateo Alvarez: squad need, scouting reports, flagged risks, and the transfer decision with cited principles.",
    "Which players had a flagged risk record and were still approved for signing?",
    "Which clubs have more than one player that we evaluated, and who are they?",
]

with st.sidebar:
    st.markdown("### 📝 Team sheet")
    for i, q in enumerate(PRESETS):
        if st.button(q, key=f"p{i}", use_container_width=True):
            st.session_state["pending"] = q
    if st.button("🔄 New match (clear chat)", use_container_width=True):
        st.session_state["chat"] = []
        st.rerun()
    use_history = st.toggle("Follow-up context", value=False, help="Send previous turns with each question")

chat = st.session_state.setdefault("chat", [])
for m in chat:
    with st.chat_message(m["role"], avatar="🎙️" if m["role"] == "assistant" else "🧢"):
        st.markdown(m["content"])
        if m.get("activity"):
            with st.expander("📋 Query plan / activity"):
                st.json(m["activity"])

q = st.chat_input("Ask about players, agents, decisions, risks…") or st.session_state.pop("pending", None)
if q:
    history = [{"role": m["role"], "content": m["content"]} for m in chat] if use_history else None
    chat.append({"role": "user", "content": q})
    with st.chat_message("user", avatar="🧢"):
        st.markdown(q)
    with st.chat_message("assistant", avatar="🎙️"):
        with st.spinner("Studying the match footage…"):
            try:
                r = ask_kb(q, history)
                st.markdown(r["answer"])
                with st.expander("📋 Query plan / activity"):
                    st.json(r["activity"])
                chat.append({"role": "assistant", "content": r["answer"], "activity": r["activity"]})
            except Exception as e:
                st.error(f"🟥 {e}")
