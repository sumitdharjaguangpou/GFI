import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px


# ==================================================
# GFI GLOBAL MARKET INTELLIGENCE
# ==================================================

st.set_page_config if False else None


# ==================================================
# GLOBAL SECTOR ETF CONFIGURATION
# ==================================================

SECTOR_ETFS = {
    "Technology": "XLK",
    "Financials": "XLF",
    "Healthcare": "XLV",
    "Energy": "XLE",
    "Consumer Discretionary": "XLY",
    "Consumer Staples": "XLP",
    "Industrials": "XLI",
    "Materials": "XLB",
    "Real Estate": "XLRE",
    "Utilities": "XLU",
    "Communication Services": "XLC"
}


# ==================================================
# INTERNATIONAL ETF CONFIGURATION
# ==================================================

GLOBAL_ETFS = {
    "United States": {
        "S&P 500 ETF": "SPY",
        "NASDAQ 100 ETF": "QQQ",
        "Dow Jones ETF": "DIA",
        "Russell 2000 ETF": "IWM"
    },

    "India": {
        "India ETF": "INDA"
    },

    "Europe": {
        "Europe ETF": "VGK",
        "Developed Markets ETF": "EFA"
    },

    "Japan": {
        "Japan ETF": "EWJ"
    },

    "China": {
        "China ETF": "FXI"
    },

    "Taiwan": {
        "Taiwan ETF": "EWT"
    }
}


# ==================================================
# HISTORICAL DATA FETCHING
# ==================================================

PERIOD_OPTIONS = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y"
}


@st.cache_data(ttl=300)
def fetch_etf_history(symbol, period):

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

        print(f"ETF data error for {symbol}: {e}")

        return pd.DataFrame()


# ==================================================
# ETF PERFORMANCE CALCULATION
# ==================================================

def calculate_etf_performance(symbol):

    data = fetch_etf_history(symbol, "5d")

    if data.empty:
        return None

    prices = data["Close"].dropna()

    if len(prices) < 2:
        return None

    current_price = float(prices.iloc[-1])
    previous_price = float(prices.iloc[-2])

    if previous_price == 0:
        return None

    change = (
        (current_price - previous_price)
        / previous_price
    ) * 100

    return {
        "Price": current_price,
        "Change (%)": change,
        "Date": prices.index[-1].strftime("%d %b %Y")
    }


# ==================================================
# BUILD SECTOR PERFORMANCE DATA
# ==================================================

@st.cache_data(ttl=300)
def get_sector_performance():

    results = []

    for sector, symbol in SECTOR_ETFS.items():

        performance = calculate_etf_performance(symbol)

        if performance is None:
            continue

        results.append({

            "Sector": sector,
            "ETF": symbol,
            "Price": performance["Price"],
            "Change (%)": performance["Change (%)"],
            "Date": performance["Date"]

        })

    return pd.DataFrame(results)


# ==================================================
# BUILD GLOBAL ETF DATA
# ==================================================

@st.cache_data(ttl=300)
def get_global_etf_performance():

    results = []

    for region, etfs in GLOBAL_ETFS.items():

        for name, symbol in etfs.items():

            performance = calculate_etf_performance(symbol)

            if performance is None:
                continue

            results.append({

                "Region": region,
                "ETF Name": name,
                "Symbol": symbol,
                "Price": performance["Price"],
                "Change (%)": performance["Change (%)"],
                "Date": performance["Date"]

            })

    return pd.DataFrame(results)


# ==================================================
# SECTOR PERFORMANCE HEATMAP
# ==================================================

def render_sector_heatmap(data):

    st.subheader("🔥 Global Sector Performance Heatmap")

    if data.empty:

        st.warning("Sector performance data is unavailable.")

        return

    heatmap = data.copy()

    fig = px.treemap(

        heatmap,

        path=["Sector"],

        values=[1] * len(heatmap),

        color="Change (%)",

        color_continuous_scale=[
            "#dc2626",
            "#f8fafc",
            "#16a34a"
        ],

        color_continuous_midpoint=0,

        hover_data={
            "ETF": True,
            "Change (%)": ":.2f",
            "Price": ":.2f"
        },

        title="Daily Sector Performance"

    )

    fig.update_layout(

        template="plotly_white",

        height=430,

        margin=dict(
            l=10,
            r=10,
            t=50,
            b=10
        )

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# SECTOR PERFORMANCE CHART
# ==================================================

def render_sector_chart(data):

    st.subheader("📊 Sector Performance Comparison")

    if data.empty:

        st.warning("No sector data available.")

        return

    chart_data = data.sort_values(
        "Change (%)",
        ascending=True
    )

    fig = px.bar(

        chart_data,

        x="Change (%)",

        y="Sector",

        orientation="h",

        color="Change (%)",

        color_continuous_scale=[
            "#dc2626",
            "#f8fafc",
            "#16a34a"
        ],

        color_continuous_midpoint=0,

        text="Change (%)",

        title="Daily Sector Returns"

    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(

        template="plotly_white",

        height=500,

        showlegend=False,

        coloraxis_showscale=False,

        xaxis_title="Daily Change (%)",

        yaxis_title="",

        margin=dict(
            l=10,
            r=50,
            t=50,
            b=20
        )

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# HISTORICAL SECTOR COMPARISON
# ==================================================

def render_historical_sector_comparison():

    st.subheader("📈 Historical Sector Comparison")

    col1, col2 = st.columns(2)

    with col1:

        selected_period = st.selectbox(

            "Historical Period",

            list(PERIOD_OPTIONS.keys()),

            index=3,

            key="sector_period"

        )

    with col2:

        selected_sectors = st.multiselect(

            "Select Sectors",

            list(SECTOR_ETFS.keys()),

            default=[
                "Technology",
                "Financials",
                "Healthcare"
            ],

            key="selected_sectors"

        )

    if not selected_sectors:

        st.info("Select at least one sector.")

        return

    chart_data = []

    period = PERIOD_OPTIONS[selected_period]

    with st.spinner("Loading historical sector data..."):

        for sector in selected_sectors:

            symbol = SECTOR_ETFS[sector]

            history = fetch_etf_history(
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

            normalized = (
                prices / starting_price
            ) * 100

            for date, value in normalized.items():

                chart_data.append({

                    "Date": date,
                    "Sector": sector,
                    "Performance": value

                })

    if not chart_data:

        st.warning("Historical sector data is unavailable.")

        return

    df = pd.DataFrame(chart_data)

    fig = px.line(

        df,

        x="Date",

        y="Performance",

        color="Sector",

        title="Relative Sector Performance (Starting Value = 100)"

    )

    fig.update_layout(

        template="plotly_white",

        height=450,

        hovermode="x unified",

        xaxis_title="Date",

        yaxis_title="Indexed Performance",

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


# ==================================================
# GLOBAL ETF TRACKER
# ==================================================

def render_global_etf_tracker():

    st.subheader("🌐 International ETF Tracker")

    data = get_global_etf_performance()

    if data.empty:

        st.warning("International ETF data is unavailable.")

        return

    selected_region = st.selectbox(

        "Select Region",

        ["All Regions"] + list(GLOBAL_ETFS.keys()),

        key="global_etf_region"

    )

    if selected_region != "All Regions":

        data = data[
            data["Region"] == selected_region
        ]

    display_data = data.copy()

    display_data["Price"] = display_data["Price"].map(
        lambda x: f"{x:,.2f}"
    )

    display_data["Change (%)"] = display_data[
        "Change (%)"
    ].map(
        lambda x: f"{x:+.2f}%"
    )

    st.dataframe(

        display_data,

        use_container_width=True,

        hide_index=True

    )


# ==================================================
# MAIN MARKET INTELLIGENCE DASHBOARD
# ==================================================

def render_market_intelligence():

    st.title("🌍 Global Market Intelligence")

    st.caption(
        "Global sector analysis, international ETF tracking "
        "and cross-market performance."
    )

    st.markdown("---")

    # LOAD SECTOR DATA

    with st.spinner("Analysing global sector performance..."):

        sector_data = get_sector_performance()

    # SECTOR OVERVIEW

    st.subheader("📊 Global Sector Overview")

    if sector_data.empty:

        st.warning(
            "Unable to retrieve sector performance data. "
            "Please try again later."
        )

    else:

        columns = st.columns(4)

        for i, (_, row) in enumerate(
            sector_data.iterrows()
        ):

            with columns[i % 4]:

                st.metric(

                    label=row["Sector"],

                    value=f"{row['Price']:,.2f}",

                    delta=f"{row['Change (%)']:+.2f}%"

                )

        # TOP AND BOTTOM SECTORS

        st.markdown("---")

        st.subheader("🏆 Sector Leaders and Laggards")

        left, right = st.columns(2)

        strongest = sector_data.loc[
            sector_data["Change (%)"].idxmax()
        ]

        weakest = sector_data.loc[
            sector_data["Change (%)"].idxmin()
        ]

        with left:

            st.success(

                f"**Leading Sector: {strongest['Sector']}**\n\n"
                f"{strongest['Change (%)']:+.2f}%"

            )

        with right:

            st.error(

                f"**Weakest Sector: {weakest['Sector']}**\n\n"
                f"{weakest['Change (%)']:+.2f}%"

            )

        # CHARTS

        st.markdown("---")

        render_sector_chart(sector_data)

        st.markdown("---")

        render_sector_heatmap(sector_data)

        # HISTORICAL COMPARISON

        st.markdown("---")

        render_historical_sector_comparison()

        # SECTOR TABLE

        st.markdown("---")

        st.subheader("📋 Sector Performance Data")

        st.dataframe(

            sector_data.sort_values(
                "Change (%)",
                ascending=False
            ),

            use_container_width=True,

            hide_index=True

        )

        csv = sector_data.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(

            label="⬇️ Download Sector Data",

            data=csv,

            file_name="gfi_sector_performance.csv",

            mime="text/csv"

        )

    # INTERNATIONAL ETF TRACKER

    st.markdown("---")

    render_global_etf_tracker()

    # DISCLAIMER

    st.markdown("---")

    st.caption(

        "Data Source: Yahoo Finance. Sector performance uses "
        "US-listed sector ETFs as proxies. International ETFs "
        "represent regional market exposure and are not direct "
        "measurements of entire national stock markets. "
        "Market data may be delayed."

    )