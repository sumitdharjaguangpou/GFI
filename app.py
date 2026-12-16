import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="GFI | Global Financial Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# MODULE IMPORTS
# ==========================================

from modules.overview import render_overview
from modules.stock_analysis import render_stock_analysis
from modules.company_fundamentals import render_company_fundamentals
from modules.corporate_announcements import render_corporate_announcements
from modules.institutional_intelligence import render_institutional_intelligence
from modules.company_news import render_company_news
from modules.crypto import render_crypto
from modules.styles import apply_custom_styles
from modules.global_markets import render_global_markets
from modules.market_intelligence import render_market_intelligence
from modules.economic_intelligence import render_economic_overview
from modules.events_calendar import render_events_calendar
from modules.ai_market_impact import render_ai_market_impact

from modules.market_news import (
    render_global_news,
    render_indian_news
)

# NEW: AI MARKET INTELLIGENCE
from modules.ai_market_intelligence import render_ai_market_intelligence


# ==========================================
# APPLY APPLICATION DESIGN
# ==========================================

apply_custom_styles()


# ==========================================
# PAGE REGISTRY
# ==========================================

PAGES = {

    "Overview": render_overview,

    "Global Markets": render_global_markets,

    "Market Intelligence": render_market_intelligence,

    # NEW AI MODULE
    "AI Market Intelligence": render_ai_market_intelligence,
    
    "AI Market Impact Analysis": render_ai_market_impact,

    "Economic Intelligence": render_economic_overview,

    "Financial Events Calendar": render_events_calendar,

    "Stock Analysis": render_stock_analysis,

    "Company Fundamentals": render_company_fundamentals,

    "Corporate Announcements": render_corporate_announcements,

    "Institutional Intelligence": render_institutional_intelligence,

    "Global Market News": render_global_news,

    "Indian Market News": render_indian_news,

    "Company News": render_company_news,

    "Cryptocurrency": render_crypto,

}


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    """
    <div class="gfi-side-brand">
        <div class="mark">GFI</div>
        <div>
            <div class="name">GFI</div>
            <div class="tag">GLOBAL FINANCIAL INTELLIGENCE</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


section = st.sidebar.radio(
    "Navigation",
    list(PAGES.keys()),
    label_visibility="collapsed",
)


st.sidebar.markdown("---")

st.sidebar.caption(
    "Your Financial Intelligence Platform"
)


# ==========================================
# PAGE ROUTING
# ==========================================

PAGES[section]()


# ==========================================
# FOOTER
# ==========================================

st.markdown(
    """
    <div class="gfi-footer">
        GFI | Global Financial Intelligence &nbsp;·&nbsp;
        Market data may be delayed. Information is for research and educational purposes.
    </div>
    """,
    unsafe_allow_html=True,
)
