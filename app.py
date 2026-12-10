import streamlit as st
import yfinance as yf
import pandas as pd
import requests
import feedparser
import plotly.graph_objects as go
from datetime import datetime
from modules.corporate_announcements import render_corporate_announcements

from modules.institutional_intelligence import render_institutional_intelligence

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Global Financial Intelligence",
    page_icon="🌍",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: white;
}
h1, h2, h3 {
    color: #ffffff;
}
.news-card {
    background: #172235;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 12px;
}
.news-card a {
    color: #60a5fa;
    text-decoration: none;
    font-size: 17px;
}
.small-text {
    color: #9ca3af;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------

section = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Stock Analysis",
        "Company Fundamentals",
        "Corporate Announcements",
        "Institutional Intelligence",
        "Global Market News",
        "Indian Market News",
        "Company News",
        "Cryptocurrency"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Global Financial Intelligence")
st.sidebar.caption("Financial information platform")

# ---------------- MARKET DATA ----------------

@st.cache_data(ttl=300)
def get_market_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="2d")

        if len(data) >= 2:
            previous = float(data["Close"].iloc[-2])
            current = float(data["Close"].iloc[-1])

            change = ((current - previous) / previous) * 100

            return current, change

        elif len(data) == 1:
            return float(data["Close"].iloc[-1]), 0

    except Exception:
        pass

    return None, None


def market_card(name, symbol):
    price, change = get_market_data(symbol)

    if price is not None:
        st.metric(
            name,
            f"{price:,.2f}",
            f"{change:+.2f}%"
        )
    else:
        st.metric(name, "Unavailable")


# ---------------- NEWS SERVICE ----------------

NEWS_FEEDS = {
    "Global": [
        "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
    ],

    "India": [
        "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "https://www.moneycontrol.com/rss/marketreports.xml",
    ],

    "Crypto": [
        "https://www.coindesk.com/arc/outboundfeeds/rss/",
        "https://cointelegraph.com/rss",
    ]
}


@st.cache_data(ttl=300)
def get_news(category):

    articles = []

    for url in NEWS_FEEDS.get(category, []):

        try:
            feed = feedparser.parse(url)

            for entry in feed.entries[:15]:

                articles.append({
                    "title": entry.get("title", "Untitled"),
                    "link": entry.get("link", "#"),
                    "published": entry.get(
                        "published",
                        "Publication date unavailable"
                    ),
                    "source": feed.feed.get("title", "News source")
                })

        except Exception:
            continue

    return articles


def display_news(category):

    articles = get_news(category)

    if not articles:
        st.warning(
            "News is temporarily unavailable. "
            "Please try again later."
        )
        return

    for article in articles:

        st.markdown(
            f"""
            <div class="news-card">
                <a href="{article['link']}" target="_blank">
                    {article['title']}
                </a>
                <p class="small-text">
                    {article['source']} |
                    {article['published']}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


# ---------------- CRYPTO DATA ----------------

@st.cache_data(ttl=300)
def get_crypto():

    url = "https://api.coingecko.com/api/v3/coins/markets"

    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 15,
        "page": 1,
        "sparkline": "false"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return pd.DataFrame(response.json())

    except Exception:
        return pd.DataFrame()


# ---------------- OVERVIEW ----------------

if section == "Overview":

    st.title("🌍 Global Financial Intelligence")

    st.caption(
        f"Financial intelligence dashboard | "
        f"{datetime.now().strftime('%d %B %Y, %H:%M')}"
    )

    st.markdown("---")

    st.subheader("Global Market Overview")

    columns = st.columns(5)

    indices = [
        ("NIFTY 50", "^NSEI"),
        ("SENSEX", "^BSESN"),
        ("S&P 500", "^GSPC"),
        ("NASDAQ", "^IXIC"),
        ("FTSE 100", "^FTSE")
    ]

    for col, (name, symbol) in zip(columns, indices):
        with col:
            market_card(name, symbol)

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("🌎 International Financial News")
        display_news("Global")

    with right:
        st.subheader("🇮🇳 Indian Financial News")
        display_news("India")


# ---------------- GLOBAL NEWS ----------------

elif section == "Global Market News":

    st.title("🌎 Global Market News")

    st.write(
        "Latest international financial and stock market headlines."
    )

    display_news("Global")


# ---------------- INDIAN NEWS ----------------

elif section == "Indian Market News":

    st.title("🇮🇳 Indian Market Intelligence")

    st.write(
        "Indian stock market and financial headlines."
    )

    display_news("India")


# ---------------- COMPANY NEWS ----------------

elif section == "Company News":

    st.title("🏢 Company News Search")

    company = st.text_input(
        "Enter company name",
        placeholder="Example: Reliance Industries"
    )

    if st.button("Search Company News"):

        if company.strip():

            st.subheader(f"News about {company}")

            url = "https://news.google.com/rss/search"

            params = {
                "q": company + " stock market",
                "hl": "en-IN",
                "gl": "IN",
                "ceid": "IN:en"
            }

            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=15
                )

                feed = feedparser.parse(response.content)

                if feed.entries:

                    for entry in feed.entries[:25]:

                        st.markdown(
                            f"""
                            <div class="news-card">
                                <a href="{entry.link}" target="_blank">
                                    {entry.title}
                                </a>
                                <p class="small-text">
                                    {entry.get('published', '')}
                                </p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                else:
                    st.info("No news articles found.")

            except Exception as error:
                st.error(f"Unable to retrieve news: {error}")

        else:
            st.warning("Please enter a company name.")


# ---------------- CRYPTOCURRENCY ----------------

elif section == "Cryptocurrency":

    st.title("₿ Cryptocurrency Intelligence")

    st.write(
        "Cryptocurrency market data and latest crypto news."
    )

    crypto_data = get_crypto()

    if not crypto_data.empty:

        display_columns = [
            "name",
            "symbol",
            "current_price",
            "market_cap",
            "price_change_percentage_24h",
            "total_volume"
        ]

        available = [
            col for col in display_columns
            if col in crypto_data.columns
        ]

        st.dataframe(
            crypto_data[available],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Cryptocurrency data is temporarily unavailable.")

    st.markdown("---")

    st.subheader("Latest Cryptocurrency News")

    display_news("Crypto")


# ---------------- STOCK ANALYSIS ----------------

elif section == "Stock Analysis":

    st.title("📈 Stock & Market Analysis")

    st.write(
        "Analyse Indian and international stocks "
        "using historical market data."
    )

    col1, col2 = st.columns([3, 1])

    with col1:
        symbol = st.text_input(
            "Enter Stock Symbol",
            placeholder="Example: RELIANCE.NS, TCS.NS, AAPL"
        )

    with col2:
        period = st.selectbox(
            "Historical Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            index=3
        )

    if st.button("Analyse Stock", type="primary"):

        if symbol.strip():

            symbol = symbol.strip().upper()

            with st.spinner("Fetching stock information..."):

                try:

                    ticker = yf.Ticker(symbol)

                    data = ticker.history(
                        period=period,
                        auto_adjust=True
                    )

                    if data.empty:

                        st.error(
                            "No stock data found. "
                            "Check the stock symbol."
                        )

                    else:

                        current_price = float(
                            data["Close"].iloc[-1]
                        )

                        previous_price = float(
                            data["Close"].iloc[-2]
                        ) if len(data) > 1 else current_price

                        change = current_price - previous_price

                        change_percent = (
                            (change / previous_price) * 100
                            if previous_price else 0
                        )

                        st.subheader(
                            f"Analysis: {symbol}"
                        )

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Latest Available Price",
                            f"{current_price:,.2f}",
                            f"{change:+.2f}"
                        )

                        c2.metric(
                            "Daily Change",
                            f"{change_percent:+.2f}%"
                        )

                        c3.metric(
                            "Trading Volume",
                            f"{int(data['Volume'].iloc[-1]):,}"
                        )

                        st.markdown("---")

                        st.subheader(
                            "Historical Price Chart"
                        )

                        fig = go.Figure()

                        fig.add_trace(
                            go.Candlestick(
                                x=data.index,
                                open=data["Open"],
                                high=data["High"],
                                low=data["Low"],
                                close=data["Close"],
                                name=symbol
                            )
                        )

                        fig.update_layout(
                            template="plotly_dark",
                            height=550,
                            xaxis_rangeslider_visible=False,
                            title=f"{symbol} Price Movement",
                            yaxis_title="Price",
                            xaxis_title="Date"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                        st.markdown("---")

                        st.subheader(
                            "Historical Market Data"
                        )

                        st.dataframe(
                            data.tail(20).sort_index(
                                ascending=False
                            ),
                            use_container_width=True
                        )

                except Exception as error:

                    st.error(
                        f"Unable to analyse stock: {error}"
                    )

        else:

            st.warning(
                "Please enter a valid stock symbol."
            )

# ---------------- COMPANY FUNDAMENTALS ----------------

elif section == "Company Fundamentals":

    st.title("🏢 Company Fundamentals")

    st.write(
        "Explore company valuation, profitability, "
        "financial strength and historical performance."
    )

    symbol = st.text_input(
        "Enter Stock Symbol",
        placeholder="Example: RELIANCE.NS, TCS.NS, AAPL"
    )

    if st.button("Analyse Company", type="primary"):

        if symbol.strip():

            symbol = symbol.strip().upper()

            with st.spinner("Analysing company financials..."):

                try:

                    ticker = yf.Ticker(symbol)

                    info = ticker.info

                    if not info or info.get("quoteType") is None:
                        st.warning(
                            "Company information is unavailable. "
                            "Please check the stock symbol."
                        )

                    else:

                        # COMPANY PROFILE

                        st.markdown("---")

                        st.subheader(
                            info.get("longName", symbol)
                        )

                        st.write(
                            info.get(
                                "longBusinessSummary",
                                "Company description unavailable."
                            )
                        )

                        st.markdown("---")

                        # KEY FINANCIAL METRICS

                        st.subheader("Key Financial Indicators")

                        def display_value(value, suffix=""):

                            if value is None:
                                return "N/A"

                            try:
                                return f"{value:,.2f}{suffix}"
                            except (ValueError, TypeError):
                                return "N/A"

                        market_cap = info.get("marketCap")
                        pe_ratio = info.get("trailingPE")
                        eps = info.get("trailingEps")
                        roe = info.get("returnOnEquity")
                        debt_equity = info.get("debtToEquity")
                        dividend = info.get("dividendYield")

                        def format_market_cap(value):

                            if value is None:
                                return "N/A"

                            if value >= 1_000_000_000_000:
                                return f"{value / 1_000_000_000_000:.2f}T"

                            if value >= 1_000_000_000:
                                return f"{value / 1_000_000_000:.2f}B"

                            if value >= 1_000_000:
                                return f"{value / 1_000_000:.2f}M"

                            return f"{value:,.0f}"

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Market Capitalisation",
                            format_market_cap(market_cap)
                        )

                        c2.metric(
                            "P/E Ratio",
                            display_value(pe_ratio)
                        )

                        c3.metric(
                            "EPS",
                            display_value(eps)
                        )

                        c4, c5, c6 = st.columns(3)

                        c4.metric(
                            "Return on Equity",
                            display_value(
                                roe * 100 if roe is not None else None,
                                "%"
                            )
                        )

                        c5.metric(
                            "Debt-to-Equity",
                            display_value(debt_equity)
                        )

                        c6.metric(
                            "Dividend Yield",
                            display_value(
                                dividend * 100
                                if dividend is not None else None,
                                "%"
                            )
                        )

                        st.markdown("---")

                        # PROFITABILITY AND REVENUE

                        st.subheader("Financial Performance")

                        col1, col2 = st.columns(2)

                        with col1:

                            st.write("**Revenue**")

                            st.write(
                                format_market_cap(
                                    info.get("totalRevenue")
                                )
                            )

                            st.write("**Gross Profit**")

                            st.write(
                                format_market_cap(
                                    info.get("grossProfits")
                                )
                            )

                        with col2:

                            st.write("**Net Income**")

                            st.write(
                                format_market_cap(
                                    info.get("netIncomeToCommon")
                                )
                            )

                            st.write("**Operating Margin**")

                            operating_margin = info.get(
                                "operatingMargins"
                            )

                            st.write(
                                display_value(
                                    operating_margin * 100
                                    if operating_margin is not None
                                    else None,
                                    "%"
                                )
                            )

                        st.markdown("---")

                        # ANNUAL INCOME STATEMENT

                        st.subheader("Annual Income Statement")

                        financials = ticker.financials

                        if financials is not None and not financials.empty:

                            income_statement = financials.copy()

                            income_statement.columns = [
                                str(col.year)
                                for col in income_statement.columns
                            ]

                            preferred_rows = [
                                "Total Revenue",
                                "Gross Profit",
                                "Operating Income",
                                "Net Income",
                                "EBITDA"
                            ]

                            available_rows = [
                                row for row in preferred_rows
                                if row in income_statement.index
                            ]

                            if available_rows:

                                st.dataframe(
                                    income_statement.loc[
                                        available_rows
                                    ],
                                    use_container_width=True
                                )

                            else:

                                st.info(
                                    "Detailed income statement "
                                    "information is unavailable."
                                )

                        else:

                            st.info(
                                "Annual income statement is unavailable."
                            )

                        st.markdown("---")

                        # BALANCE SHEET

                        st.subheader("Balance Sheet")

                        balance_sheet = ticker.balance_sheet

                        if balance_sheet is not None and not balance_sheet.empty:

                            balance_sheet.columns = [
                                str(col.year)
                                for col in balance_sheet.columns
                            ]

                            st.dataframe(
                                balance_sheet.head(12),
                                use_container_width=True
                            )

                        else:

                            st.info(
                                "Balance sheet information is unavailable."
                            )

                except Exception as error:

                    st.error(
                        f"Unable to retrieve company financials: {error}"
                    )

        else:

            st.warning("Please enter a stock symbol.")

# ---------------- CORPORATE ANNOUNCEMENTS ----------------

elif section == "Corporate Announcements":

    render_corporate_announcements()


# ---------------- INSTITUTIONAL INTELLIGENCE ----------------

elif section == "Institutional Intelligence":

    render_institutional_intelligence()
    
# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "Global Financial Intelligence | "
    "Market data may be delayed. "
    "Information is for research and educational purposes."
)