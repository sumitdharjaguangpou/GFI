import streamlit as st
import yfinance as yf
import streamlit.components.v1 as components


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
    ("HANG SENG", "^HSI")
]


# ==========================================
# FETCH MARKET DATA
# ==========================================

@st.cache_data(ttl=300)
def get_market_data(symbol):

    try:
        ticker = yf.Ticker(symbol)

        data = ticker.history(
            period="5d",
            interval="1d"
        )

        data = data.dropna(subset=["Close"])

        if len(data) >= 2:

            previous = float(data["Close"].iloc[-2])
            current = float(data["Close"].iloc[-1])

            if previous == 0:
                return current, None

            change = ((current - previous) / previous) * 100

            return current, change

        elif len(data) == 1:

            return float(data["Close"].iloc[-1]), None

    except Exception as e:

        print(f"Market data error for {symbol}: {e}")

    return None, None


# ==========================================
# RENDER COMPACT MARKET OVERVIEW
# ==========================================

def render_market_overview():

    st.subheader("🌍 Global Market Indices")

    st.caption(
        "Major global stock market performance"
    )

    market_data = []

    for name, symbol in MARKET_INDICES:

        price, change = get_market_data(symbol)

        if price is not None:

            market_data.append({
                "name": name,
                "price": f"{price:,.2f}",
                "change": (
                    f"{change:+.2f}%"
                    if change is not None
                    else "N/A"
                ),
                "positive": change is not None and change >= 0,
                "available": True
            })

        else:

            market_data.append({
                "name": name,
                "price": "N/A",
                "change": "--",
                "positive": False,
                "available": False
            })

    # ======================================
    # COMPACT HORIZONTAL MARKET CARDS
    # ======================================

    cards_html = ""

    for item in market_data:

        if not item["available"]:
            change_class = "neutral"
        elif item["positive"]:
            change_class = "positive"
        else:
            change_class = "negative"

        cards_html += f"""
        <div class="market-card">

            <div class="market-name">
                {item['name']}
            </div>

            <div class="market-price">
                {item['price']}
            </div>

            <div class="market-change {change_class}">
                {item['change']}
            </div>

        </div>
        """

    html = f"""
    <style>

        * {{
            box-sizing: border-box;
        }}

        .market-container {{
            display: grid;
            grid-template-columns: repeat(10, minmax(0, 1fr));
            gap: 7px;
            width: 100%;
            font-family: Arial, sans-serif;
        }}

        .market-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 7px;
            padding: 11px 5px;
            min-width: 0;
            text-align: center;
        }}

        .market-name {{
            font-size: 10px;
            font-weight: 700;
            color: #64748b;
            white-space: nowrap;
        }}

        .market-price {{
            font-size: 13px;
            font-weight: 700;
            color: #142b4a;
            margin-top: 8px;
            white-space: nowrap;
        }}

        .market-change {{
            font-size: 11px;
            font-weight: 700;
            margin-top: 5px;
            white-space: nowrap;
        }}

        .positive {{
            color: #16a34a;
        }}

        .negative {{
            color: #dc2626;
        }}

        .neutral {{
            color: #64748b;
        }}

        @media (max-width: 900px) {{
            .market-container {{
                grid-template-columns: repeat(5, minmax(0, 1fr));
            }}
        }}

        @media (max-width: 500px) {{
            .market-container {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
        }}

    </style>

    <div class="market-container">
        {cards_html}
    </div>
    """

    components.html(
        html,
        height=105,
        scrolling=False
    )