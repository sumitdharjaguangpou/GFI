import streamlit as st
import requests
import pandas as pd

from datetime import date, timedelta


# ==========================================
# GFI FINANCIAL EVENTS CALENDAR
# ==========================================

FINNHUB_BASE_URL = "https://finnhub.io/api/v1"


# ==========================================
# GET FINNHUB API KEY
# ==========================================

def get_finnhub_key():

    try:
        return st.secrets["FINNHUB_API_KEY"]

    except Exception:
        return None


# ==========================================
# FETCH EARNINGS CALENDAR
# ==========================================

@st.cache_data(ttl=1800)
def fetch_earnings_calendar(api_key, start_date, end_date):

    if not api_key:
        return pd.DataFrame()

    url = f"{FINNHUB_BASE_URL}/calendar/earnings"

    params = {
        "from": start_date,
        "to": end_date,
        "international": "true",
        "token": api_key
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        result = response.json()

        events = result.get("earningsCalendar", [])

        if not events:
            return pd.DataFrame()

        df = pd.DataFrame(events)

        required_columns = [
            "date",
            "symbol",
            "hour",
            "epsEstimate",
            "epsActual",
            "revenueEstimate",
            "revenueActual"
        ]

        for column in required_columns:

            if column not in df.columns:
                df[column] = None

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        return df

    except Exception as e:

        print(f"Earnings calendar error: {e}")

        return pd.DataFrame()


# ==========================================
# FETCH IPO CALENDAR
# ==========================================

@st.cache_data(ttl=1800)
def fetch_ipo_calendar(api_key, start_date, end_date):

    if not api_key:
        return pd.DataFrame()

    url = f"{FINNHUB_BASE_URL}/calendar/ipo"

    params = {
        "from": start_date,
        "to": end_date,
        "token": api_key
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        result = response.json()

        events = result.get("ipoCalendar", [])

        if not events:
            return pd.DataFrame()

        df = pd.DataFrame(events)

        return df

    except Exception as e:

        print(f"IPO calendar error: {e}")

        return pd.DataFrame()


# ==========================================
# EARNINGS CALENDAR DISPLAY
# ==========================================

def render_earnings_calendar(api_key, start_date, end_date):

    st.subheader("📊 Company Earnings Calendar")

    data = fetch_earnings_calendar(
        api_key,
        start_date,
        end_date
    )

    if data.empty:

        st.info(
            "No earnings events were returned for the "
            "selected period."
        )

        return

    data = data.sort_values("date")

    search = st.text_input(
        "Search company symbol",
        placeholder="Example: AAPL, MSFT, NVDA"
    )

    if search:

        data = data[
            data["symbol"].astype(str).str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if data.empty:

        st.warning("No matching earnings events found.")

        return

    display = data.copy()

    display["date"] = display["date"].dt.strftime(
        "%d %b %Y"
    )

    display = display.rename(
        columns={
            "date": "Date",
            "symbol": "Symbol",
            "hour": "Announcement Time",
            "epsEstimate": "Estimated EPS",
            "epsActual": "Actual EPS",
            "revenueEstimate": "Estimated Revenue",
            "revenueActual": "Actual Revenue"
        }
    )

    columns = [
        "Date",
        "Symbol",
        "Announcement Time",
        "Estimated EPS",
        "Actual EPS",
        "Estimated Revenue",
        "Actual Revenue"
    ]

    st.dataframe(
        display[columns],
        use_container_width=True,
        hide_index=True
    )

    csv = data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Earnings Calendar",
        data=csv,
        file_name="gfi_earnings_calendar.csv",
        mime="text/csv"
    )


# ==========================================
# IPO CALENDAR DISPLAY
# ==========================================

def render_ipo_calendar(api_key, start_date, end_date):

    st.subheader("🚀 Global IPO Calendar")

    data = fetch_ipo_calendar(
        api_key,
        start_date,
        end_date
    )

    if data.empty:

        st.info(
            "No IPO events were returned for the "
            "selected period."
        )

        return

    if "date" in data.columns:

        data["date"] = pd.to_datetime(
            data["date"],
            errors="coerce"
        )

        data = data.sort_values("date")

        data["date"] = data["date"].dt.strftime(
            "%d %b %Y"
        )

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )

    csv = data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download IPO Calendar",
        data=csv,
        file_name="gfi_ipo_calendar.csv",
        mime="text/csv"
    )


# ==========================================
# MAIN EVENTS CALENDAR
# ==========================================

def render_events_calendar():

    st.title("📅 Global Financial Events Calendar")

    st.caption(
        "Track corporate earnings announcements "
        "and upcoming initial public offerings."
    )

    st.markdown("---")

    api_key = get_finnhub_key()

    if not api_key:

        st.warning(
            "Finnhub API key is not configured. "
            "Add FINNHUB_API_KEY to Streamlit Secrets "
            "to activate the calendar."
        )

        st.markdown(
            "Get an API key from the "
            "[Finnhub website](https://finnhub.io/)."
        )

        return

    # ======================================
    # DATE FILTERS
    # ======================================

    today = date.today()

    col1, col2 = st.columns(2)

    with col1:

        start_date = st.date_input(
            "Start Date",
            value=today,
            key="events_start_date"
        )

    with col2:

        end_date = st.date_input(
            "End Date",
            value=today + timedelta(days=30),
            key="events_end_date"
        )

    if start_date > end_date:

        st.error("Start date cannot be after end date.")

        return

    start_string = start_date.strftime("%Y-%m-%d")

    end_string = end_date.strftime("%Y-%m-%d")

    st.markdown("---")

    # ======================================
    # CALENDAR TABS
    # ======================================

    earnings_tab, ipo_tab = st.tabs(
        [
            "📊 Earnings Calendar",
            "🚀 IPO Calendar"
        ]
    )

    with earnings_tab:

        render_earnings_calendar(
            api_key,
            start_string,
            end_string
        )

    with ipo_tab:

        render_ipo_calendar(
            api_key,
            start_string,
            end_string
        )

    st.markdown("---")

    st.caption(
        "Data source: Finnhub. Availability, historical "
        "coverage and API limits depend on your subscription. "
        "Announcement dates and estimates may change."
    )