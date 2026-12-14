import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px


# ==========================================
# GLOBAL MARKET CONFIGURATION
# ==========================================

GLOBAL_INDICES = {
    "India": {
        "NIFTY 50": "^NSEI",
        "SENSEX": "^BSESN"
    },

    "North America": {
        "S&P 500": "^GSPC",
        "NASDAQ": "^IXIC",
        "DOW JONES": "^DJI"
    },

    "Europe": {
        "FTSE 100": "^FTSE",
        "DAX 40": "^GDAXI",
        "CAC 40": "^FCHI"
    },

    "Asia-Pacific": {
        "NIKKEI 225": "^N225",
        "HANG SENG": "^HSI"
    }
}


PERIOD_OPTIONS = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y"
}


# ==========================================
# FETCH HISTORICAL MARKET DATA
# ==========================================

@st.cache_data(ttl=300)
def fetch_index_history(symbol, period):

    try:

        ticker = yf.Ticker(symbol)

        data = ticker.history(
            period=period,
            interval="1d",
            auto_adjust=True
        )

        if data.empty:
            return pd.DataFrame()

        data = data.dropna(subset=["Close"])

        return data

    except Exception as e:

        print(f"Historical data error for {symbol}: {e}")

        return pd.DataFrame()


# ==========================================
# FETCH INDEX PERFORMANCE
# ==========================================

@st.cache_data(ttl=300)
def fetch_index_performance():

    results = []

    for region, indices in GLOBAL_INDICES.items():

        for name, symbol in indices.items():

            data = fetch_index_history(symbol, "5d")

            if data.empty:
                continue

            latest_price = float(data["Close"].iloc[-1])

            if len(data) >= 2:

                previous_price = float(data["Close"].iloc[-2])

                if previous_price != 0:

                    change = (
                        (latest_price - previous_price)
                        / previous_price
                    ) * 100

                else:
                    change = None

            else:
                change = None

            results.append({

                "Region": region,
                "Index": name,
                "Price": latest_price,
                "Change (%)": change,
                "Date": data.index[-1].strftime("%d %b %Y")

            })

    return pd.DataFrame(results)


# ==========================================
# RENDER GLOBAL MARKET DASHBOARD
# ==========================================

def render_global_markets():

    st.title("🌍 Global Markets Dashboard")

    st.caption(
        "Monitor major international stock market indices "
        "and compare their historical performance."
    )

    st.markdown("---")

    # ======================================
    # REGION FILTER
    # ======================================

    selected_region = st.selectbox(

        "Select Market Region",

        [
            "All Regions",
            "India",
            "North America",
            "Europe",
            "Asia-Pacific"
        ]

    )

    # ======================================
    # FETCH PERFORMANCE DATA
    # ======================================

    with st.spinner("Fetching global market data..."):

        performance = fetch_index_performance()

    if performance.empty:

        st.warning(
            "Unable to retrieve global market data. "
            "Please try again later."
        )

        return

    # ======================================
    # FILTER DATA
    # ======================================

    if selected_region != "All Regions":

        filtered_data = performance[
            performance["Region"] == selected_region
        ]

    else:

        filtered_data = performance.copy()

    # ======================================
    # MARKET PERFORMANCE CARDS
    # ======================================

    st.subheader("📊 Market Performance")

    columns = st.columns(5)

    for i, (_, row) in enumerate(
        filtered_data.iterrows()
    ):

        with columns[i % 5]:

            change = row["Change (%)"]

            if pd.notna(change):

                st.metric(

                    label=row["Index"],

                    value=f"{row['Price']:,.2f}",

                    delta=f"{change:+.2f}%"

                )

            else:

                st.metric(

                    label=row["Index"],

                    value=f"{row['Price']:,.2f}",

                    delta="N/A"

                )

    st.markdown("---")

    # ======================================
    # TOP AND BOTTOM PERFORMERS
    # ======================================

    st.subheader("🏆 Market Leaders and Laggards")

    valid_data = filtered_data.dropna(
        subset=["Change (%)"]
    )

    if not valid_data.empty:

        strongest = valid_data.loc[
            valid_data["Change (%)"].idxmax()
        ]

        weakest = valid_data.loc[
            valid_data["Change (%)"].idxmin()
        ]

        left, right = st.columns(2)

        with left:

            st.success(
                f"**Top Performer: {strongest['Index']}**\n\n"
                f"{strongest['Change (%)']:+.2f}%"
            )

        with right:

            st.error(
                f"**Weakest Performer: {weakest['Index']}**\n\n"
                f"{weakest['Change (%)']:+.2f}%"
            )

    else:

        st.info("Performance comparison is currently unavailable.")

    st.markdown("---")

    # ======================================
    # HISTORICAL PERFORMANCE CHART
    # ======================================

    st.subheader("📈 Historical Market Performance")

    chart_col1, chart_col2 = st.columns([1, 2])

    with chart_col1:

        selected_period = st.selectbox(

            "Select Time Period",

            list(PERIOD_OPTIONS.keys()),

            index=3

        )

    with chart_col2:

        available_indices = list(
            GLOBAL_INDICES.get(
                selected_region,
                {
                    name: symbol
                    for region_data in GLOBAL_INDICES.values()
                    for name, symbol in region_data.items()
                }
            ).keys()
        )

        selected_indices = st.multiselect(

            "Compare Indices",

            available_indices,

            default=available_indices[:3]

        )

    # ======================================
    # BUILD COMPARISON DATA
    # ======================================

    if selected_indices:

        chart_data = []

        period = PERIOD_OPTIONS[selected_period]

        with st.spinner("Preparing historical comparison..."):

            for index_name in selected_indices:

                symbol = next(

                    symbol
                    for region_data in GLOBAL_INDICES.values()
                    for name, symbol in region_data.items()
                    if name == index_name

                )

                history = fetch_index_history(
                    symbol,
                    period
                )

                if history.empty:
                    continue

                prices = history["Close"].dropna()

                if prices.empty:
                    continue

                starting_price = prices.iloc[0]

                if starting_price == 0:
                    continue

                normalized_prices = (
                    prices / starting_price
                ) * 100

                for date, value in normalized_prices.items():

                    chart_data.append({

                        "Date": date,
                        "Index": index_name,
                        "Performance": value

                    })

        if chart_data:

            chart_df = pd.DataFrame(chart_data)

            fig = px.line(

                chart_df,

                x="Date",

                y="Performance",

                color="Index",

                title=(
                    "Relative Performance Comparison "
                    "(Starting Value = 100)"
                )

            )

            fig.update_layout(

                template="plotly_white",

                height=480,

                hovermode="x unified",

                xaxis_title="Date",

                yaxis_title="Indexed Performance",

                legend_title="Market Index",

                margin=dict(
                    l=20,
                    r=20,
                    t=60,
                    b=20
                )

            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.warning(
                "Historical comparison data is unavailable."
            )

    else:

        st.info("Please select at least one index.")

    st.markdown("---")

    # ======================================
    # GLOBAL MARKET DATA TABLE
    # ======================================

    st.subheader("📋 Global Market Data")

    display_data = filtered_data.copy()

    display_data["Price"] = display_data["Price"].map(
        lambda x: f"{x:,.2f}"
    )

    display_data["Change (%)"] = display_data[
        "Change (%)"
    ].map(
        lambda x: f"{x:+.2f}%" if pd.notna(x) else "N/A"
    )

    st.dataframe(

        display_data,

        use_container_width=True,

        hide_index=True

    )

    # ======================================
    # DATA DISCLAIMER
    # ======================================

    st.caption(
        "Source: Yahoo Finance. Data availability and update "
        "frequency may vary by exchange. Figures are indicative "
        "and may be delayed."
    )