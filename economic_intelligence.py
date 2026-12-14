import streamlit as st
import pandas as pd
import requests
import plotly.express as px


# ==========================================
# GFI ECONOMIC INTELLIGENCE
# ==========================================

COUNTRIES = {
    "India": "IND",
    "United States": "USA",
    "China": "CHN",
    "Japan": "JPN",
    "Germany": "DEU",
    "United Kingdom": "GBR",
    "France": "FRA",
    "Brazil": "BRA",
    "Canada": "CAN",
    "Australia": "AUS"
}


INDICATORS = {
    "GDP Growth": "NY.GDP.MKTP.KD.ZG",
    "Inflation": "FP.CPI.TOTL.ZG",
    "Unemployment": "SL.UEM.TOTL.ZS",
    "GDP (Current USD)": "NY.GDP.MKTP.CD",
    "Population": "SP.POP.TOTL"
}


# ==========================================
# FETCH WORLD BANK DATA
# ==========================================

@st.cache_data(ttl=86400)
def fetch_economic_data(indicator):

    results = []

    country_codes = ";".join(COUNTRIES.values())

    url = (
        "https://api.worldbank.org/v2/country/"
        f"{country_codes}/indicator/{indicator}"
    )

    params = {
        "format": "json",
        "per_page": 2000,
        "date": "2010:2026"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=25
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list) or len(data) < 2:
            return pd.DataFrame()

        for item in data[1]:

            if item["value"] is None:
                continue

            results.append({

                "Country": item["country"]["value"],

                "Country Code": item["countryiso3code"],

                "Year": int(item["date"]),

                "Value": float(item["value"])

            })

        return pd.DataFrame(results)

    except Exception as e:

        print(f"World Bank API error: {e}")

        return pd.DataFrame()


# ==========================================
# FORMAT LARGE ECONOMIC VALUES
# ==========================================

def format_value(value, indicator):

    if pd.isna(value):
        return "N/A"

    if indicator == "GDP (Current USD)":

        if value >= 1_000_000_000_000:
            return f"${value / 1_000_000_000_000:.2f}T"

        return f"${value / 1_000_000_000:.2f}B"

    if indicator == "Population":

        return f"{value / 1_000_000:.2f}M"

    return f"{value:.2f}%"


# ==========================================
# COUNTRY FILTER
# ==========================================

def filter_countries(data):

    if data.empty:
        return data

    selected = st.multiselect(

        "Select Countries",

        list(COUNTRIES.keys()),

        default=[
            "India",
            "United States",
            "China",
            "Japan",
            "Germany"
        ],

        key="economic_country_filter"

    )

    return data[data["Country"].isin(selected)]


# ==========================================
# ECONOMIC OVERVIEW
# ==========================================

def render_economic_overview():

    st.title("🌐 Economic & Macroeconomic Intelligence")

    st.caption(
        "Monitor global economic indicators and compare "
        "the economic performance of major economies."
    )

    st.markdown("---")

    selected_indicator = st.selectbox(

        "Select Economic Indicator",

        list(INDICATORS.keys()),

        key="economic_indicator"

    )

    indicator_code = INDICATORS[selected_indicator]

    with st.spinner("Retrieving international economic data..."):

        data = fetch_economic_data(indicator_code)

    if data.empty:

        st.error(
            "Unable to retrieve economic data. "
            "Please try again later."
        )

        return

    filtered_data = filter_countries(data)

    if filtered_data.empty:

        st.warning("Select at least one country.")

        return

    # ======================================
    # LATEST AVAILABLE COUNTRY VALUES
    # ======================================

    latest = (
        filtered_data
        .sort_values("Year")
        .groupby("Country")
        .tail(1)
        .sort_values("Value", ascending=False)
    )

    st.subheader(
        f"📊 Latest Available {selected_indicator}"
    )

    columns = st.columns(5)

    for i, (_, row) in enumerate(latest.iterrows()):

        with columns[i % 5]:

            st.metric(

                label=row["Country"],

                value=format_value(
                    row["Value"],
                    selected_indicator
                ),

                help=f"Reference year: {row['Year']}"

            )

    st.caption(
        "Values are based on the latest available observation "
        "for each selected country. Reporting years may differ."
    )

    st.markdown("---")

    # ======================================
    # HISTORICAL ECONOMIC TREND
    # ======================================

    st.subheader("📈 Historical Economic Trends")

    chart_data = filtered_data.sort_values("Year")

    fig = px.line(

        chart_data,

        x="Year",

        y="Value",

        color="Country",

        markers=True,

        title=f"{selected_indicator} — Historical Comparison"

    )

    fig.update_layout(

        template="plotly_white",

        height=480,

        hovermode="x unified",

        xaxis_title="Year",

        yaxis_title=selected_indicator,

        legend_title="Country"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    # ======================================
    # COUNTRY RANKING
    # ======================================

    st.subheader("🏆 Country Comparison")

    ranking = latest.sort_values(
        "Value",
        ascending=False
    ).copy()

    ranking["Value"] = ranking["Value"].apply(
        lambda x: format_value(x, selected_indicator)
    )

    st.dataframe(

        ranking[
            ["Country", "Year", "Value"]
        ],

        use_container_width=True,

        hide_index=True

    )

    st.markdown("---")

    # ======================================
    # DOWNLOAD DATA
    # ======================================

    csv = filtered_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        "⬇️ Download Economic Data",

        data=csv,

        file_name="gfi_economic_data.csv",

        mime="text/csv"

    )

    st.markdown("---")

    st.caption(
        "Source: World Bank Open Data. Economic indicators "
        "are updated according to the reporting schedules "
        "of individual countries. Figures may be revised."
    )