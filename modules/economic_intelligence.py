"""
GFI Economic & Macroeconomic Intelligence
Data: World Bank Open Data. Optional AI briefing: Groq.
"""

import html
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

logger = logging.getLogger(__name__)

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
    "Australia": "AUS",
    "South Korea": "KOR",
    "Turkey": "TUR",
    "Italy": "ITA",
    "Russia": "RUS",
    "Mexico": "MEX",
    "Indonesia": "IDN",
    "Saudi Arabia": "SAU",
    "South Africa": "ZAF",
    "Argentina": "ARG",
    "Spain": "ESP",
    "Netherlands": "NLD",
    "Switzerland": "CHE",
    "Sweden": "SWE",
    "Poland": "POL",
    "Belgium": "BEL",
    "Thailand": "THA",
    "Norway": "NOR",
    "Austria": "AUT",
    "United Arab Emirates": "ARE",
    "Singapore": "SGP",
    "Malaysia": "MYS",
    "Philippines": "PHL",
    "Vietnam": "VNM",
    "Egypt": "EGY",
    "Pakistan": "PAK",
    "Bangladesh": "BGD",
    "Nigeria": "NGA",
    "Iran": "IRN",
    "Iraq": "IRQ",
    "Chile": "CHL",
    "Colombia": "COL",
    "Peru": "PER",
    "New Zealand": "NZL",
    "Israel": "ISR",
    "Greece": "GRC",
    "Portugal": "PRT",
    "Czech Republic": "CZE",
    "Hungary": "HUN",
    "Romania": "ROU",
    
}
CODE_TO_NAME = {code: name for name, code in COUNTRIES.items()}
DEFAULT_COUNTRIES = ["India", "United States", "China", "Japan", "Germany"]

INDICATOR_META = {
    "GDP Growth":            {"code": "NY.GDP.MKTP.KD.ZG",    "unit": "pct",    "better": "high"},
    "Inflation":             {"code": "FP.CPI.TOTL.ZG",       "unit": "pct",    "better": "low"},
    "Unemployment":          {"code": "SL.UEM.TOTL.ZS",       "unit": "pct",    "better": "low"},
    "GDP (Current USD)":     {"code": "NY.GDP.MKTP.CD",       "unit": "usd",    "better": "high"},
    "GDP per Capita":        {"code": "NY.GDP.PCAP.CD",       "unit": "usd_pc", "better": "high"},
    "Exports (% of GDP)":    {"code": "NE.EXP.GNFS.ZS",       "unit": "pct",    "better": None},
    "Current Account (% of GDP)": {"code": "BN.CAB.XOKA.GD.ZS", "unit": "pct",  "better": None},
    "FDI Inflows (% of GDP)": {"code": "BX.KLT.DINV.WD.GD.ZS", "unit": "pct",   "better": "high"},
    "Real Interest Rate":    {"code": "FR.INR.RINR",          "unit": "pct",    "better": None},
    "Foreign Reserves":      {"code": "FI.RES.TOTL.CD",       "unit": "usd",    "better": "high"},
    "Exchange Rate (per USD)": {"code": "PA.NUS.FCRF",        "unit": "index",  "better": None},
    "Population":            {"code": "SP.POP.TOTL",          "unit": "people", "better": None},
}

# Name -> World Bank code. Imported by modules/ai_market_impact.py.
INDICATORS = {
    name: INDICATOR_META[name]["code"]
    for name in ("GDP Growth", "Inflation", "Unemployment", "GDP (Current USD)", "Population")
}

GROQ_MODEL = "openai/gpt-oss-120b"


# ==========================================
# DATA
# ==========================================

def _fetch_one(indicator_code):
    """Fetch one indicator for all countries. Raises on failure."""
    url = (
        "https://api.worldbank.org/v2/country/"
        f"{';'.join(COUNTRIES.values())}/indicator/{indicator_code}"
    )
    params = {"format": "json", "per_page": 2000, "date": f"2000:{date.today().year}"}
    response = requests.get(url, params=params, timeout=25)
    response.raise_for_status()
    payload = response.json()

    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise ValueError(f"No data returned for {indicator_code}")

    return [
        {
            "Country": CODE_TO_NAME[item["countryiso3code"]],
            "Year": int(item["date"]),
            "Value": float(item["value"]),
        }
        for item in payload[1]
        if item["value"] is not None and item["countryiso3code"] in CODE_TO_NAME
    ]


@st.cache_data(ttl=86400, show_spinner=False)
def _cached_indicator(indicator):
    return _fetch_one(indicator)


def fetch_economic_data(indicator):
    """DataFrame for one indicator code; empty if the request fails.
    Imported by modules/ai_market_impact.py."""
    try:
        records = _cached_indicator(indicator)
    except (requests.RequestException, ValueError, KeyError) as error:
        logger.warning("World Bank API error: %s", error)
        return pd.DataFrame()
    rows = [{**r, "Country Code": COUNTRIES[r["Country"]]} for r in records]
    return pd.DataFrame(rows, columns=["Country", "Country Code", "Year", "Value"])


@st.cache_data(ttl=86400, show_spinner=False)
def load_all_indicators():
    """Fetch every indicator in parallel. Returns (dataframe, failed_names)."""
    def safe(item):
        name, meta = item
        try:
            return name, _fetch_one(meta["code"])
        except (requests.RequestException, ValueError, KeyError) as error:
            logger.warning("World Bank API error (%s): %s", name, error)
            return name, None

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(safe, INDICATOR_META.items()))

    rows, failed = [], []
    for name, records in results:
        if records is None:
            failed.append(name)
        else:
            rows.extend({**record, "Indicator": name} for record in records)

    return pd.DataFrame(rows, columns=["Country", "Year", "Value", "Indicator"]), failed


# ==========================================
# ANALYTICS
# ==========================================

def format_value(value, indicator):
    if pd.isna(value):
        return "N/A"
    unit = INDICATOR_META[indicator]["unit"]
    if unit == "usd":
        if abs(value) >= 1e12:
            return f"${value / 1e12:.2f}T"
        if abs(value) >= 1e9:
            return f"${value / 1e9:.2f}B"
        if abs(value) >= 1e6:
            return f"${value / 1e6:.2f}M"
        return f"${value:,.0f}"
    if unit == "usd_pc":
        return f"${value:,.0f}"
    if unit == "people":
        return f"{value / 1e6:,.1f}M"
    if unit == "index":
        return f"{value:,.2f}"
    return f"{value:.2f}%"


def format_change(change, previous, indicator):
    """Percentage points for rates, percent change for levels."""
    if pd.isna(change):
        return None
    if INDICATOR_META[indicator]["unit"] == "pct":
        return f"{change:+.2f} pp"
    if previous == 0 or pd.isna(previous):
        return None
    return f"{change / abs(previous) * 100:+.1f}%"


def summarise(series_data, indicator):
    """One row per country: latest, change, 5-year average and volatility."""
    rows = []
    for country, group in series_data.groupby("Country"):
        series = group.set_index("Year")["Value"].sort_index()
        if series.empty:
            continue
        year, latest = series.index[-1], series.iloc[-1]
        previous = series.get(year - 1, float("nan"))
        window = series[series.index > year - 5]
        rows.append({
            "Country": country,
            "Year": int(year),
            "Latest": latest,
            "Previous": previous,
            "Change": latest - previous,
            "5Y Average": window.mean(),
            "5Y Volatility": window.std(),
            "History": series.tail(10).tolist(),
        })

    table = pd.DataFrame(rows)
    if table.empty:
        return table
    ascending = INDICATOR_META[indicator]["better"] == "low"
    return table.sort_values("Latest", ascending=ascending).reset_index(drop=True)


def key_insights(table, indicator):
    """Plain-language findings calculated from the data (no AI)."""
    if len(table) < 2 or table["Latest"].isna().all():
        return []

    top = table.loc[table["Latest"].idxmax()]
    bottom = table.loc[table["Latest"].idxmin()]
    insights = [
        f"**{top['Country']}** is highest at {format_value(top['Latest'], indicator)} "
        f"({top['Year']}); **{bottom['Country']}** is lowest at "
        f"{format_value(bottom['Latest'], indicator)} ({bottom['Year']})."
    ]

    changed = table.dropna(subset=["Change", "Previous"])
    if not changed.empty:
        relative = changed["Change"]
        if INDICATOR_META[indicator]["unit"] != "pct":
            relative = changed["Change"] / changed["Previous"].abs().replace(0, pd.NA)
        relative = relative.dropna()
        if not relative.empty:
            mover = changed.loc[relative.abs().idxmax()]
            insights.append(
                f"Biggest one-year move: **{mover['Country']}** "
                f"({format_change(mover['Change'], mover['Previous'], indicator)})."
            )

    avg = table["5Y Average"]
    above = table.loc[avg.notna() & (table["Latest"] > avg), "Country"].tolist()
    insights.append(
        f"Above their own 5-year average: **{', '.join(above)}**."
        if above else "No selected country is above its own 5-year average."
    )

    if table["Year"].nunique() > 1:
        insights.append(
            f"Reporting years range from {table['Year'].min()} to "
            f"{table['Year'].max()}, so compare with care."
        )
    return insights


def latest_matrix(data, countries):
    """Latest value of every indicator, countries as rows."""
    subset = data[data["Country"].isin(countries)]
    latest = (
        subset.sort_values("Year")
        .groupby(["Country", "Indicator"], as_index=False)
        .tail(1)
    )
    return latest.pivot(index="Country", columns="Indicator", values="Value")


# ==========================================
# AI BRIEFING (OPTIONAL)
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def generate_briefing(facts, _api_key):
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {_api_key}"},
        json={
            "model": GROQ_MODEL,
            "temperature": 0.2,
            "max_completion_tokens": 2000,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a macroeconomic analyst. Use only the figures supplied. "
                        "Quote the year with each figure. Do not invent data or forecasts. "
                        "Write plain text under 220 words with these headings: "
                        "Overview, Strengths, Risks, What to watch."
                    ),
                },
                {"role": "user", "content": facts},
            ],
        },
        timeout=60,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    if not content:
        raise ValueError("The model returned an empty answer.")
    return content


def _groq_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


# ==========================================
# UI
# ==========================================

def _section(label, hint=""):
    st.markdown(
        f'<div class="gfi-section"><span class="label">{html.escape(label)}</span>'
        f'<span class="hint">{html.escape(hint)}</span></div>',
        unsafe_allow_html=True,
    )


def _style_chart(figure, height=430):
    figure.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        legend_title_text="",
    )
    st.plotly_chart(figure, use_container_width=True)


def _render_snapshot(table, indicator):
    _section("Latest readings", "Change is against the previous year")
    better = INDICATOR_META[indicator]["better"]
    columns = st.columns(5)

    for i, row in table.iterrows():
        change = format_change(row["Change"], row["Previous"], indicator)
        # The key tells styles.py how to colour the card
        prefix = {"low": "inverse", "high": "normal", None: "neutral"}[better]
        with columns[i % 5], st.container(key=f"{prefix}_eco_{i}"):
            st.metric(
                label=row["Country"],
                value=format_value(row["Latest"], indicator),
                delta=change,
                delta_color={"low": "inverse", "high": "normal", None: "off"}[better],
                help=f"Reference year: {row['Year']}",
            )

    _section("Key insights", "Calculated from the data")
    for line in key_insights(table, indicator):
        st.markdown(f"- {line}".replace("$", "\\$"))


def _render_trends(series_data, indicator):
    first, last = int(series_data["Year"].min()), int(series_data["Year"].max())
    left, right = st.columns([3, 1])
    with left:
        if first < last:
            start, end = st.slider("Period", first, last, (max(first, last - 15), last), key="eco_period")
        else:
            start, end = first, last
    with right:
        rebase = st.toggle(
            "Rebase to 100",
            key="eco_rebase",
            disabled=INDICATOR_META[indicator]["unit"] == "pct",
            help="Compare growth of levels from a common starting point.",
        )

    chart = series_data[series_data["Year"].between(start, end)].sort_values("Year").copy()
    axis = indicator
    if rebase and INDICATOR_META[indicator]["unit"] != "pct" and not chart.empty:
        counts = chart.groupby("Year")["Country"].nunique()
        common = counts[counts == chart["Country"].nunique()]
        if common.empty:
            st.info("No year is reported by all selected countries, so rebasing is unavailable.")
        else:
            base_year = int(common.index.min())
            base = (
                chart[chart["Year"] == base_year]
                .drop_duplicates(subset=["Country"], keep="last")
                .set_index("Country")["Value"]
            )
            chart = chart[chart["Year"] >= base_year].copy()
            chart["Value"] = chart["Value"] / chart["Country"].map(base) * 100
            axis = f"Index ({base_year} = 100)"

    figure = px.line(chart, x="Year", y="Value", color="Country", markers=True, labels={"Value": axis})
    figure.update_layout(hovermode="x unified")
    _style_chart(figure)


def _render_comparison(table, indicator):
    _section("Ranking", "Best first where a direction applies, otherwise highest first")
    figure = px.bar(table, x="Latest", y="Country", orientation="h", labels={"Latest": indicator})
    figure.update_yaxes(autorange="reversed", title="")
    _style_chart(figure, height=max(260, 45 * len(table)))

    display = pd.DataFrame({
        "Country": table["Country"],
        "Year": table["Year"],
        "Latest": [format_value(v, indicator) for v in table["Latest"]],
        "1Y Change": [
            format_change(r.Change, r.Previous, indicator) or "N/A" for r in table.itertuples()
        ],
        "5Y Average": [format_value(v, indicator) for v in table["5Y Average"]],
        "5Y Volatility (std dev)": [format_value(v, indicator) for v in table["5Y Volatility"]],
        "10Y Trend": table["History"],
    })
    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={"10Y Trend": st.column_config.LineChartColumn("10Y Trend")},
    )


def _render_profile(data, countries):
    country = st.selectbox("Country", countries, key="eco_profile_country")
    records = []
    for name in INDICATOR_META:
        subset = data[(data["Country"] == country) & (data["Indicator"] == name)]
        if subset.empty:
            continue
        summary = summarise(subset, name)
        if summary.empty:
            continue
        row = summary.iloc[0]
        records.append({
            "Indicator": name,
            "Year": row["Year"],
            "Latest": format_value(row["Latest"], name),
            "1Y Change": format_change(row["Change"], row["Previous"], name) or "N/A",
            "5Y Average": format_value(row["5Y Average"], name),
            "10Y Trend": row["History"],
        })

    matrix = latest_matrix(data, [country])
    if {"Inflation", "Unemployment"}.issubset(matrix.columns) and country in matrix.index:
        misery = matrix.loc[country, "Inflation"] + matrix.loc[country, "Unemployment"]
        if pd.notna(misery):
            st.metric(
                "Misery Index",
                f"{misery:.2f}",
                help="Latest inflation plus latest unemployment. Lower is better.",
            )

    st.dataframe(
        pd.DataFrame(records),
        use_container_width=True,
        hide_index=True,
        column_config={"10Y Trend": st.column_config.LineChartColumn("10Y Trend")},
    )
    return country, records


def _render_relationships(data, countries):
    _section("Indicator relationships", "Latest values; association is not causation")
    matrix = latest_matrix(data, countries)
    options = [name for name in INDICATOR_META if name in matrix.columns]
    if len(options) < 2:
        st.info("Not enough data to compare indicators.")
        return

    left, right = st.columns(2)
    x = left.selectbox("Horizontal axis", options, index=0, key="eco_x")
    y = right.selectbox("Vertical axis", options, index=1, key="eco_y")
    if x == y:
        st.info("Choose two different indicators.")
        return

    points = matrix[[x, y]].dropna().reset_index()
    if points.empty:
        st.info("No overlapping data for these two indicators.")
        return
    figure = px.scatter(points, x=x, y=y, text="Country")
    figure.update_traces(marker_size=13, textposition="top center")
    _style_chart(figure)


def _render_briefing(country, records):
    _section(f"AI briefing: {country}", f"Model: {GROQ_MODEL}")
    api_key = _groq_key()
    if not api_key:
        st.info("Add GROQ_API_KEY to .streamlit/secrets.toml to enable AI briefings.")
        return

    facts = f"Country: {country}\n" + "\n".join(
        f"{r['Indicator']} ({r['Year']}): {r['Latest']}; 1Y change {r['1Y Change']}; "
        f"5Y average {r['5Y Average']}"
        for r in records
    )

    if st.button("Generate briefing", type="primary", key="eco_ai"):
        try:
            with st.spinner("Analysing..."):
                st.session_state["eco_briefing"] = (facts, generate_briefing(facts, api_key))
        except (requests.RequestException, ValueError, KeyError) as error:
            st.error(f"AI briefing failed: {error}")

    saved = st.session_state.get("eco_briefing")
    if saved and saved[0] == facts:
        st.markdown(
            '<div class="gfi-insight gfi-insight--neutral">'
            f'<div class="gfi-insight-body">{html.escape(saved[1]).replace("$", "&#36;")}</div>'
            '<div class="gfi-insight-meta">AI-generated. Check figures against the table. '
            'Not investment advice.</div></div>',
            unsafe_allow_html=True,
        )


def render_economic_overview():
    st.title("🌐 Economic & Macroeconomic Intelligence")
    st.caption("Track, compare and interpret the major economies.")

    with st.spinner("Retrieving international economic data..."):
        data, failed = load_all_indicators()

    if failed:
        load_all_indicators.clear()

    if data.empty:
        st.error("Unable to retrieve economic data. Please try again later.")
        return
    if failed:
        st.warning(f"Temporarily unavailable: {', '.join(failed)}.")

    available = [name for name in INDICATOR_META if name in set(data["Indicator"])]
    left, right = st.columns([1, 2])
    indicator = left.selectbox("Economic Indicator", available, key="economic_indicator")
    countries = right.multiselect(
        "Countries", list(COUNTRIES), default=DEFAULT_COUNTRIES, key="economic_country_filter"
    )
    if not countries:
        st.warning("Select at least one country.")
        return

    series_data = data[(data["Indicator"] == indicator) & data["Country"].isin(countries)]
    if series_data.empty:
        st.warning("No data for this selection.")
        return
    table = summarise(series_data, indicator)
    if table.empty:
        st.warning("No summary data for this selection.")
        return

    snapshot, trends, comparison, profile, relations = st.tabs(
        ["Snapshot", "Trends", "Comparison", "Country Profile", "Relationships"]
    )
    with snapshot:
        _render_snapshot(table, indicator)
    with trends:
        _render_trends(series_data, indicator)
    with comparison:
        _render_comparison(table, indicator)
    with profile:
        country, records = _render_profile(data, countries)
        _render_briefing(country, records)
    with relations:
        _render_relationships(data, countries)

    export = data[data["Country"].isin(countries)]
    st.download_button(
        "⬇️ Download all indicators (CSV)",
        data=export.to_csv(index=False).encode("utf-8"),
        file_name="gfi_economic_data.csv",
        mime="text/csv",
    )
    st.caption(
        "Source: World Bank Open Data. Figures are annual, may lag by a year or more "
        "and may be revised."
    )
