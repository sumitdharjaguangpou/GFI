"""
Global market overview  ->  modules/market_data.py

Fetches major index prices with yfinance and renders them as a responsive
grid of compact cards (10 across on desktop, 5 on tablets, 3 and 2 on phones).
"""

import html
import logging

import streamlit as st
import yfinance as yf

logger = logging.getLogger(__name__)


# ==========================================
# GLOBAL MARKET INDEX CONFIGURATION
# ==========================================

MARKET_INDICES = [
    ("NIFTY 50", "^NSEI"),
    ("SENSEX", "^BSESN"),
    ("S&P 500", "^GSPC"),
    ("NASDAQ", "^IXIC"),
    ("DOW JONES", "^DJI"),
    ("FTSE 100", "^FTSE"),
    ("DAX 40", "^GDAXI"),
    ("CAC 40", "^FCHI"),
    ("NIKKEI 225", "^N225"),
    ("HANG SENG", "^HSI"),
]


# ==========================================
# FETCH MARKET DATA
# ==========================================

@st.cache_data(ttl=300, show_spinner=False)
def get_market_data(symbol):
    """Return (last_close, percent_change_vs_previous_close); None values on failure."""
    try:
        data = yf.Ticker(symbol).history(period="5d", interval="1d")
        data = data.dropna(subset=["Close"])

        if len(data) >= 2:
            previous = float(data["Close"].iloc[-2])
            current = float(data["Close"].iloc[-1])
            if previous == 0:
                return current, None
            return current, ((current - previous) / previous) * 100

        if len(data) == 1:
            return float(data["Close"].iloc[-1]), None

    except Exception as exc:
        logger.warning("Market data error for %s: %s", symbol, exc)

    return None, None


# ==========================================
# STYLES (injected together with the cards)
# ==========================================

# NOTE: no indentation and no blank lines anywhere in this string.
# Streamlit's markdown parser turns indented text into a code block and
# ends an HTML block at the first blank line, which would show raw HTML.
_MARKET_CSS = """<style>
.gfi-market-container, .gfi-market-container * { box-sizing: border-box; }
.gfi-market-container { display: grid; grid-template-columns: repeat(10, minmax(0, 1fr)); gap: 8px; width: 100%; font-family: var(--font, "Inter", "Segoe UI", Arial, sans-serif); }
.gfi-market-card { background: var(--surface, var(--secondary-background-color, #ffffff)); border: 1px solid var(--border, rgba(128, 128, 128, .22)); border-top: 3px solid var(--border-strong, #cbd5e1); border-radius: 8px; padding: 9px 6px 10px 6px; min-width: 0; text-align: center; box-shadow: 0 1px 2px rgba(15, 23, 42, .05); transition: border-color .15s ease, box-shadow .15s ease, transform .15s ease; }
.gfi-market-card:hover { box-shadow: 0 6px 16px -6px rgba(15, 23, 42, .18); transform: translateY(-1px); }
.gfi-market-card.positive { border-top-color: var(--up, #059669); }
.gfi-market-card.negative { border-top-color: var(--down, #dc2626); }
.gfi-market-name { font-size: 10px; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; color: var(--text-muted, #64748b); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.gfi-market-price { font-size: 14px; font-weight: 750; color: var(--text-strong, #0f172a); margin-top: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-variant-numeric: tabular-nums; letter-spacing: -.01em; }
.gfi-market-change { display: inline-block; font-size: 11px; font-weight: 700; margin-top: 5px; padding: 1px 7px; border-radius: 999px; white-space: nowrap; font-variant-numeric: tabular-nums; }
.gfi-market-change.positive { color: var(--up, #059669); background: var(--up-bg, #ecfdf5); }
.gfi-market-change.negative { color: var(--down, #dc2626); background: var(--down-bg, #fef2f2); }
.gfi-market-change.neutral { color: #94a3b8; background: transparent; }
@media (max-width: 1100px) { .gfi-market-container { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
@media (max-width: 700px) { .gfi-market-container { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px; } }
@media (max-width: 480px) { .gfi-market-container { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; } .gfi-market-name { font-size: 11px; } .gfi-market-price { font-size: 15px; } .gfi-market-change { font-size: 12px; } }
</style>"""


# ==========================================
# CARD BUILDERS
# ==========================================

def _build_item(name, symbol):
    """Fetch one index and return the values needed to draw its card."""
    price, change = get_market_data(symbol)

    if price is None:
        return {"name": name, "price": "N/A", "change": "--", "state": "neutral"}

    if change is None:
        return {"name": name, "price": f"{price:,.2f}", "change": "N/A", "state": "neutral"}

    arrow = "▲" if change >= 0 else "▼"
    return {
        "name": name,
        "price": f"{price:,.2f}",
        "change": f"{arrow} {change:+.2f}%",
        "state": "positive" if change >= 0 else "negative",
    }


def _card_html(item):
    # One line per card, no indentation (see note on _MARKET_CSS).
    return (
        f'<div class="gfi-market-card {item["state"]}">'
        f'<div class="gfi-market-name">{html.escape(item["name"])}</div>'
        f'<div class="gfi-market-price">{html.escape(item["price"])}</div>'
        f'<div class="gfi-market-change {item["state"]}">{html.escape(item["change"])}</div>'
        f"</div>"
    )


# ==========================================
# RESPONSIVE GLOBAL MARKET OVERVIEW
# ==========================================

def render_market_overview():
    items = [_build_item(name, symbol) for name, symbol in MARKET_INDICES]
    cards = "".join(_card_html(item) for item in items)

    # Render the CSS and the grid together (the original rendered only the cards).
    st.markdown(
        f'{_MARKET_CSS}<div class="gfi-market-container">{cards}</div>',
        unsafe_allow_html=True,
    )
