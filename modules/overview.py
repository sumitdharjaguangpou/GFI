"""
GFI Overview dashboard  ->  modules/overview.py

Layout:
    1. Compact header bar (brand, subtitle, date/time)
    2. Global market overview (compact index cards)
    3. International and Indian financial news (two panels, stacked on small screens)

The market-data and news-fetching logic is untouched; this module only handles
layout, presentation and error isolation.
"""

import html
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from modules.market_data import render_market_overview
from modules.market_news import display_news

logger = logging.getLogger(__name__)


# ==========================================
# CONFIGURATION
# ==========================================

DISPLAY_TIMEZONE = "Asia/Kolkata"   # Streamlit Cloud runs in UTC; show local market time
NEWS_PANEL_HEIGHT = 640             # px; gives equal, independently scrolling news panels
SHOW_MARKET_HEADING = True          # set False if market_data.py already prints its own heading

NEWS_PANELS = (
    # (heading, hint, region passed to display_news)
    ("International Financial News", "Global markets · macro · policy", "Global"),
    ("Indian Financial News", "NSE · BSE · RBI · economy", "India"),
)


# ==========================================
# SMALL HELPERS
# ==========================================

def _now():
    """Return the current datetime in the display timezone (falls back to server time)."""
    try:
        return datetime.now(ZoneInfo(DISPLAY_TIMEZONE))
    except Exception:  # missing tz database, bad name, etc.
        logger.warning("Timezone %s unavailable; using server time", DISPLAY_TIMEZONE)
        return datetime.now()


def _section_heading(label: str, hint: str = "") -> None:
    """Compact uppercase section title with an optional right-aligned hint."""
    hint_html = f'<span class="hint">{html.escape(hint)}</span>' if hint else ""
    st.markdown(
        f'<div class="gfi-section"><span class="label">{html.escape(label)}</span>{hint_html}</div>',
        unsafe_allow_html=True,
    )


def _safe_render(render_fn, *args, label: str) -> None:
    """Run a render function; a failure shows a short notice instead of breaking the page."""
    try:
        render_fn(*args)
    except Exception:
        logger.exception("Failed to render %s", label)
        st.warning(f"{label} is temporarily unavailable. Please try again shortly.")


def _news_container():
    """Fixed-height scrollable container; falls back to a plain one on older Streamlit."""
    try:
        return st.container(height=NEWS_PANEL_HEIGHT, border=True)
    except TypeError:
        return st.container()


# ==========================================
# PAGE SECTIONS
# ==========================================

def _render_header() -> None:
    now = _now()
    tz = html.escape(now.strftime("%Z") or "")
    st.markdown(
        f"""
        <div class="gfi-header">
            <div class="brand">
                <div class="mark">GFI</div>
                <div>
                    <p class="title">GFI</p>
                    <p class="subtitle">Global Financial Intelligence</p>
                </div>
            </div>
            <div class="clock">
                <div class="date">{now.strftime('%A, %d %B %Y')}</div>
                <div class="time">{now.strftime('%H:%M')}<span class="tz">{tz}</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_market_section() -> None:
    if SHOW_MARKET_HEADING:
        _section_heading("Global Markets", "Major indices · data may be delayed")
    _safe_render(render_market_overview, label="Market overview")


def _render_news_section() -> None:
    columns = st.columns(len(NEWS_PANELS), gap="medium")

    for index, (column, (heading, hint, region)) in enumerate(zip(columns, NEWS_PANELS)):
        with column:
            if index == 0:
                # Marker used by the CSS so this column pair stacks on tablets and phones
                st.markdown('<span class="gfi-news-row"></span>', unsafe_allow_html=True)
            _section_heading(heading, hint)
            with _news_container():
                _safe_render(display_news, region, label=heading)


# ==========================================
# PUBLIC ENTRY POINT
# ==========================================

def render_overview() -> None:
    _render_header()
    _render_market_section()
    _render_news_section()
