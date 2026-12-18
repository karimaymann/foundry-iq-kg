import streamlit as st

CSS = """
<style>
.stApp {
  background:
    repeating-linear-gradient(90deg, rgba(255,255,255,.025) 0 80px, transparent 80px 160px),
    linear-gradient(180deg, #06210f 0%, #0a2f17 100%);
}
h1, h2, h3 { letter-spacing: .5px; }
.hero {
  border: 2px solid rgba(255,255,255,.55); border-radius: 14px; padding: 1.6rem 2rem;
  background: linear-gradient(135deg, rgba(34,197,94,.25), rgba(6,33,15,.6));
  position: relative; overflow: hidden; margin-bottom: 1.2rem;
}
.hero::after { content:""; position:absolute; right:-60px; top:-60px; width:220px; height:220px;
  border:2px solid rgba(255,255,255,.25); border-radius:50%; }
.hero h1 { margin:0; font-size:2.4rem; }
.hero p { margin:.4rem 0 0; opacity:.85; }
.card { border:1px solid rgba(255,255,255,.18); border-radius:12px; padding:1rem 1.2rem;
  background: rgba(0,0,0,.25); height:100%; }
.card h4 { margin:0 0 .3rem; }
.legend span { display:inline-block; margin:2px 10px 2px 0; font-size:.85rem; }
.dot { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:5px; }
[data-testid="stSidebar"] { border-right: 2px solid rgba(255,255,255,.2); }
</style>
"""


def apply(title: str, subtitle: str = "", icon: str = "⚽"):
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        f'<div class="hero"><h1>{icon} {title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True
    )


def require_config() -> bool:
    from football_ui.core import is_configured

    if not is_configured():
        st.error(
            "🟥 **Red card:** `SEARCH_ENDPOINT` is not set. Copy `.env.example` to `.env`, fill it in, "
            "and run `az login` (the app uses `DefaultAzureCredential`)."
        )
        return False
    return True
