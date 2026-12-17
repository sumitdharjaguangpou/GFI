"""
GFI Financial Events Calendar: earnings and IPOs (Finnhub).
"""

import logging
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

logger = logging.getLogger(__name__)

FINNHUB_BASE_URL = "https://finnhub.io/api/v1"

SESSIONS = {"bmo": "Before open", "amc": "After close", "dmh": "During market"}

EARNINGS_COLUMNS = [
    "date", "symbol", "hour", "quarter", "year",
    "epsEstimate", "epsActual", "revenueEstimate", "revenueActual",
]
IPO_COLUMNS = [
    "date", "symbol", "name", "exchange", "status",
    "price", "numberOfShares", "totalSharesValue",
]


def get_finnhub_key():
    try:
        return st.secrets["FINNHUB_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


# ==========================================
# DATA
# ==========================================

@st.cache_data(ttl=1800, show_spinner=False)
def _get(endpoint, params, _api_key):
    """GET from Finnhub. Raises on failure, so errors are never cached.
    The key goes in a header so it cannot appear in logged URLs."""
    response = requests.get(
        f"{FINNHUB_BASE_URL}/{endpoint}",
        params=params,
        headers={"X-Finnhub-Token": _api_key},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()


def _safe_get(endpoint, params, api_key):
    """Return the response, or None after showing why it failed."""
    try:
        return _get(endpoint, params, api_key)
    except requests.HTTPError as error:
        status = error.response.status_code
        message = {
            401: "Finnhub rejected the API key.",
            403: "Your Finnhub plan does not include this data.",
            429: "Finnhub rate limit reached. Wait a minute and retry.",
        }.get(status, f"Finnhub request failed (HTTP {status}).")
    except (requests.RequestException, ValueError):
        message = "Could not reach Finnhub. Please try again."
    logger.warning("Finnhub %s: %s", endpoint, message)
    st.error(message)
    return None


def _to_frame(events, columns):
    frame = pd.DataFrame(events or [])
    if frame.empty:
        return frame
    for column in columns:
        if column not in frame.columns:
            frame[column] = None
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    return frame


def fetch_earnings_calendar(api_key, start_date, end_date):
    if not api_key:
        return pd.DataFrame()
    params = {"from": start_date, "to": end_date, "international": "true"}
    result = _safe_get("calendar/earnings", params, api_key) or {}
    return _to_frame(result.get("earningsCalendar"), EARNINGS_COLUMNS)


def fetch_ipo_calendar(api_key, start_date, end_date):
    if not api_key:
        return pd.DataFrame()
    params = {"from": start_date, "to": end_date}
    result = _safe_get("calendar/ipo", params, api_key) or {}
    return _to_frame(result.get("ipoCalendar"), IPO_COLUMNS)


# ==========================================
# ANALYTICS
# ==========================================

def _surprise(actual, estimate):
    """Percent surprise; blank when either value is missing or estimate is 0."""
    actual = pd.to_numeric(actual, errors="coerce")
    estimate = pd.to_numeric(estimate, errors="coerce")
    return (actual - estimate) / estimate.abs().where(estimate != 0) * 100


def enrich_earnings(data):
    data = data.copy()
    actual = pd.to_numeric(data["epsActual"], errors="coerce")
    estimate = pd.to_numeric(data["epsEstimate"], errors="coerce")

    data["session"] = data["hour"].map(SESSIONS).fillna("Not specified")
    data["epsSurprise"] = _surprise(data["epsActual"], data["epsEstimate"])
    data["revenueSurprise"] = _surprise(data["revenueActual"], data["revenueEstimate"])

    # Later rules override earlier ones
    data["result"] = "Not yet reported"
    data.loc[actual.notna(), "result"] = "Reported, no estimate"
    data.loc[actual > estimate, "result"] = "Beat"
    data.loc[actual < estimate, "result"] = "Miss"
    data.loc[actual == estimate, "result"] = "In line"
    return data


def _compact(value):
    """1234567 -> 1.23M. No currency symbol: currencies vary by company."""
    value = pd.to_numeric(value, errors="coerce")
    if pd.isna(value):
        return "N/A"
    for limit, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= limit:
            return f"{value / limit:.2f}{suffix}"
    return f"{value:,.0f}"


# ==========================================
# EARNINGS
# ==========================================

def _metric_row(items):
    for i, (column, (label, value, help_text)) in enumerate(zip(st.columns(len(items)), items)):
        with column:
            st.metric(label, value, help=help_text)


def _daily_chart(data, colour):
    counts = data.dropna(subset=["date"]).groupby(["date", colour]).size().reset_index(name="Events")
    if counts.empty:
        return
    figure = px.bar(counts, x="date", y="Events", color=colour, labels={"date": ""})
    figure.update_layout(
        template="plotly_white", height=300,
        margin=dict(l=10, r=10, t=10, b=10), legend_title_text="",
    )
    st.plotly_chart(figure, use_container_width=True)


def _render_company(api_key, symbols):
    with st.expander("Company lookup: profile and recent EPS record"):
        symbol = st.selectbox("Company", symbols, index=None, placeholder="Choose a symbol",
                              key="events_company")
        if not symbol:
            return
        profile = _safe_get("stock/profile2", {"symbol": symbol}, api_key)
        if profile:
            st.markdown(f"**{profile.get('name', symbol)}**")
            st.caption(" | ".join(
                str(profile[k]) for k in ("exchange", "finnhubIndustry", "country", "currency")
                if profile.get(k)
            ))
        history = _safe_get("stock/earnings", {"symbol": symbol}, api_key)
        if history:
            table = pd.DataFrame(history).reindex(
                columns=["period", "actual", "estimate", "surprisePercent"]
            )
            table.columns = ["Period", "Actual EPS", "Estimated EPS", "Surprise %"]
            st.dataframe(table, use_container_width=True, hide_index=True)
        elif history is not None:
            st.info("No EPS history available for this company.")


def render_earnings_calendar(api_key, start_date, end_date):
    st.subheader("📊 Company Earnings Calendar")

    raw = fetch_earnings_calendar(api_key, start_date, end_date)
    if raw.empty:
        st.info("No earnings events to show for the selected period.")
        return
    if len(raw) >= 1500:
        st.warning("The result may be cut off. Choose a shorter date range.")

    data = enrich_earnings(raw).sort_values(["date", "symbol"])

    c1, c2, c3 = st.columns([2, 1, 1])
    search = c1.text_input("Symbols (comma separated)", placeholder="AAPL, MSFT, NVDA",
                           key="events_search")
    sessions = c2.multiselect("Announcement time", sorted(data["session"].unique()),
                              key="events_session")
    results = c3.multiselect("Result", sorted(data["result"].unique()), key="events_result")

    terms = [t.strip().upper() for t in search.split(",") if t.strip()]
    if terms:
        symbols = data["symbol"].astype(str).str.upper()
        data = data[symbols.apply(lambda s: any(s == t or s.startswith(f"{t}.") for t in terms))]
    if sessions:
        data = data[data["session"].isin(sessions)]
    if results:
        data = data[data["result"].isin(results)]
    if data.empty:
        st.warning("No matching earnings events found.")
        return

    beats = int((data["result"] == "Beat").sum())
    misses = int((data["result"] == "Miss").sum())
    compared = beats + misses + int((data["result"] == "In line").sum())
    _metric_row([
        ("Events", f"{len(data):,}", "Events matching your filters"),
        ("Today", f"{int((data['date'].dt.date == date.today()).sum()):,}", "Scheduled today"),
        ("Beats", f"{beats:,}", "Actual EPS above estimate"),
        ("Misses", f"{misses:,}", "Actual EPS below estimate"),
        ("Beat rate", f"{beats / compared:.0%}" if compared else "N/A",
         "Share of reports that had an estimate"),
    ])

    _daily_chart(data, "session")

    surprises = data.dropna(subset=["epsSurprise"])
    if not surprises.empty:
        left, right = st.columns(2)
        for column, title, subset in (
            (left, "Biggest positive surprises",
             surprises[surprises["epsSurprise"] > 0].nlargest(5, "epsSurprise")),
            (right, "Biggest negative surprises",
             surprises[surprises["epsSurprise"] < 0].nsmallest(5, "epsSurprise")),
        ):
            column.markdown(f"**{title}**")
            table = subset[["symbol", "epsEstimate", "epsActual", "epsSurprise"]].copy()
            table.columns = ["Symbol", "Estimate", "Actual", "Surprise %"]
            column.dataframe(table.round(2), use_container_width=True, hide_index=True)
        st.caption("Very small estimates can produce very large percentage surprises.")

    display = pd.DataFrame({
        "Date": data["date"].dt.strftime("%d %b %Y"),
        "Symbol": data["symbol"],
        "Announcement Time": data["session"],
        "Result": data["result"],
        "Estimated EPS": pd.to_numeric(data["epsEstimate"], errors="coerce").round(2),
        "Actual EPS": pd.to_numeric(data["epsActual"], errors="coerce").round(2),
        "EPS Surprise %": data["epsSurprise"].round(1),
        "Estimated Revenue": data["revenueEstimate"].map(_compact),
        "Actual Revenue": data["revenueActual"].map(_compact),
        "Revenue Surprise %": data["revenueSurprise"].round(1),
    })
    st.dataframe(display, use_container_width=True, hide_index=True)

    _render_company(api_key, sorted(data["symbol"].dropna().astype(str).unique()))

    st.download_button(
        "⬇️ Download Earnings Calendar",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="gfi_earnings_calendar.csv",
        mime="text/csv",
    )


# ==========================================
# IPOs
# ==========================================

def render_ipo_calendar(api_key, start_date, end_date):
    st.subheader("🚀 Global IPO Calendar")

    data = fetch_ipo_calendar(api_key, start_date, end_date)
    if data.empty:
        st.info("No IPO events to show for the selected period.")
        return

    data = data.sort_values("date")
    data["status"] = data["status"].fillna("unknown").astype(str).str.title()
    data["offer"] = pd.to_numeric(data["totalSharesValue"], errors="coerce")

    c1, c2 = st.columns(2)
    statuses = c1.multiselect("Status", sorted(data["status"].unique()), key="events_ipo_status")
    exchanges = c2.multiselect("Exchange", sorted(data["exchange"].dropna().unique()),
                               key="events_ipo_exchange")
    if statuses:
        data = data[data["status"].isin(statuses)]
    if exchanges:
        data = data[data["exchange"].isin(exchanges)]
    if data.empty:
        st.warning("No matching IPOs found.")
        return

    largest = data.loc[data["offer"].idxmax()] if data["offer"].notna().any() else None
    _metric_row([
        ("IPOs", f"{len(data):,}", "IPOs matching your filters"),
        ("Total offer value", _compact(data["offer"].sum(min_count=1)),
         "Sum of reported values; includes every status shown"),
        ("Largest offer", _compact(largest["offer"]) if largest is not None else "N/A",
         str(largest["name"]) if largest is not None else None),
    ])

    _daily_chart(data, "status")

    display = pd.DataFrame({
        "Date": data["date"].dt.strftime("%d %b %Y"),
        "Symbol": data["symbol"],
        "Company": data["name"],
        "Exchange": data["exchange"],
        "Status": data["status"],
        "Price": data["price"],
        "Shares": data["numberOfShares"].map(_compact),
        "Offer Value": data["offer"].map(_compact),
    })
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.download_button(
        "⬇️ Download IPO Calendar",
        data=data.drop(columns="offer").to_csv(index=False).encode("utf-8"),
        file_name="gfi_ipo_calendar.csv",
        mime="text/csv",
    )


# ==========================================
# MAIN
# ==========================================

def render_events_calendar():
    st.title("📅 Global Financial Events Calendar")
    st.caption("Earnings results, surprises and initial public offerings.")

    api_key = get_finnhub_key()
    if not api_key:
        st.warning(
            "Finnhub API key is not configured. Add FINNHUB_API_KEY to "
            "Streamlit Secrets to activate the calendar."
        )
        st.markdown("Get an API key from the [Finnhub website](https://finnhub.io/).")
        return

    today = date.today()
    ranges = {
        "Next 30 days": (today, today + timedelta(days=30)),
        "Today": (today, today),
        "Next 7 days": (today, today + timedelta(days=7)),
        "Last 7 days": (today - timedelta(days=7), today),
        "Custom": None,
    }
    choice = st.radio("Period", list(ranges), horizontal=True, key="events_range")

    if ranges[choice]:
        start_date, end_date = ranges[choice]
    else:
        col1, col2 = st.columns(2)
        start_date = col1.date_input("Start Date", value=today, key="events_start_date")
        end_date = col2.date_input("End Date", value=today + timedelta(days=30),
                                   key="events_end_date")
        if start_date > end_date:
            st.error("Start date cannot be after end date.")
            return

    st.caption(f"Showing {start_date:%d %b %Y} to {end_date:%d %b %Y}")

    earnings_tab, ipo_tab = st.tabs(["📊 Earnings Calendar", "🚀 IPO Calendar"])
    with earnings_tab:
        render_earnings_calendar(api_key, start_date.isoformat(), end_date.isoformat())
    with ipo_tab:
        render_ipo_calendar(api_key, start_date.isoformat(), end_date.isoformat())

    st.caption(
        "Data source: Finnhub. Coverage and API limits depend on your subscription. "
        "Dates and estimates may change. Not investment advice."
    )
