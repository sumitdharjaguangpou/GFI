import streamlit as st
import requests


def render_corporate_announcements():

    st.title("🏢 Corporate Announcements")

    st.caption(
        "Track official corporate disclosures from "
        "Indian stock exchanges."
    )

    st.markdown("---")

    symbol = st.text_input(
        "Search NSE Company Symbol",
        placeholder="Example: RELIANCE, TCS, INFY",
        key="corporate_symbol"
    )

    announcement_type = st.selectbox(
        "Announcement Category",
        [
            "All Announcements",
            "Financial Results",
            "Board Meetings",
            "Dividend",
            "Stock Split",
            "Acquisitions",
            "Fund Raising",
            "Management Changes"
        ],
        key="announcement_category"
    )

    if st.button(
        "Fetch Announcements",
        type="primary",
        key="fetch_announcements"
    ):

        if not symbol.strip():

            st.warning("Please enter a company symbol.")
            return

        symbol = symbol.strip().upper()

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://www.nseindia.com/"
        }

        try:

            with st.spinner("Connecting to NSE India..."):

                session = requests.Session()
                session.headers.update(headers)

                session.get(
                    "https://www.nseindia.com/",
                    timeout=15
                )

                response = session.get(
                    "https://www.nseindia.com/api/corporate-announcements",
                    params={
                        "index": "equities",
                        "symbol": symbol
                    },
                    timeout=20
                )

                response.raise_for_status()

                announcements = response.json()

            if not isinstance(announcements, list):
                announcements = []

            keywords = {
                "Financial Results": ["result", "financial"],
                "Board Meetings": ["board meeting", "meeting"],
                "Dividend": ["dividend"],
                "Stock Split": ["split", "sub-division"],
                "Acquisitions": ["acquisition", "acquire", "merger"],
                "Fund Raising": ["fund raising", "fund raise", "capital"],
                "Management Changes": [
                    "appointment",
                    "resignation",
                    "director",
                    "management"
                ]
            }

            if announcement_type != "All Announcements":

                selected_keywords = keywords[announcement_type]

                announcements = [
                    item for item in announcements
                    if any(
                        word in (
                            str(item.get("desc", "")) + " " +
                            str(item.get("subject", ""))
                        ).lower()
                        for word in selected_keywords
                    )
                ]

            st.markdown("---")

            st.subheader(f"Announcements: {symbol}")

            if announcements:

                st.success(
                    f"Found {len(announcements)} announcements."
                )

                for item in announcements[:50]:

                    subject = (
                        item.get("desc")
                        or item.get("subject")
                        or "Announcement"
                    )

                    date = (
                        item.get("an_dt")
                        or item.get("dt")
                        or "Date unavailable"
                    )

                    attachment = item.get("attchmntFile")

                    with st.container(border=True):

                        st.markdown(f"**{subject}**")

                        st.caption(
                            f"Company: {symbol} | Date: {date}"
                        )

                        if attachment:

                            if not attachment.startswith("http"):

                                attachment = (
                                    "https://nsearchives.nseindia.com/"
                                    + attachment.lstrip("/")
                                )

                            st.markdown(
                                f"[View Original Disclosure]({attachment})"
                            )

            else:

                st.warning(
                    "No announcements found or NSE data is unavailable."
                )

        except requests.exceptions.RequestException as error:

            st.error("Unable to connect to NSE right now.")
            st.caption(str(error))

        except ValueError:

            st.error("NSE returned an unexpected data format.")

    st.markdown("---")

    st.subheader("Official Exchange Resources")

    st.markdown(
        """
        - [NSE Corporate Announcements](https://www.nseindia.com/companies-listing/corporate-filings-announcements)

        - [NSE Corporate Filings](https://www.nseindia.com/companies-listing/corporate-filings-application)

        - [NSE Corporate Actions](https://www.nseindia.com/companies-listing/corporate-actions)

        - [BSE Corporate Announcements](https://www.bseindia.com/corporates.html)
        """
    )