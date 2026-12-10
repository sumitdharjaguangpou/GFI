import streamlit as st


def render_institutional_intelligence():

    st.title("🏦 Institutional Intelligence")

    st.caption(
        "Monitor institutional participation, "
        "shareholding patterns and large market transactions."
    )

    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Shareholding",
            "Bulk & Block Deals",
            "FII / DII Activity",
            "Insider Disclosures"
        ]
    )

    # SHAREHOLDING

    with tab1:

        st.subheader("Company Shareholding Patterns")

        st.write(
            "Review promoter, public and institutional shareholding."
        )

        st.markdown(
            """
            - [NSE Shareholding Patterns](https://www.nseindia.com/companies-listing/corporate-filings-shareholding-pattern)

            - [BSE Shareholding Patterns](https://www.bseindia.com/corporates/Sharehold_Searchnew.aspx)
            """
        )

    # BULK AND BLOCK DEALS

    with tab2:

        st.subheader("Bulk & Block Deals")

        st.write(
            "Track disclosed large transactions in Indian equities."
        )

        st.markdown(
            """
            - [NSE Large Deals](https://www.nseindia.com/market-data/large-deals)

            - [BSE Bulk & Block Deals](https://www.bseindia.com/markets/equity/EQReports/BulknBlockDeals.aspx)
            """
        )

    # FII AND DII ACTIVITY

    with tab3:

        st.subheader("FII / DII Activity")

        st.write(
            "Monitor Foreign and Domestic Institutional Investor activity."
        )

        st.markdown(
            """
            - [NSE Market Reports](https://www.nseindia.com/reports/foreign-investment-limits)

            - [SEBI Equity Market Information](https://www.sebi.gov.in/curation/equity_cash_market.html)
            """
        )

        st.info(
            "Always verify the reporting date and whether figures "
            "are provisional or final."
        )

    # INSIDER DISCLOSURES

    with tab4:

        st.subheader("Insider Trading Disclosures")

        st.write(
            "Review regulatory disclosures by promoters, directors "
            "and designated persons."
        )

        st.markdown(
            """
            - [NSE Corporate Filings](https://www.nseindia.com/companies-listing/corporate-filings-application)

            - [SEBI Corporate Filings](https://www.sebi.gov.in/curation/corporate_filings.html)
            """
        )

    st.markdown("---")

    st.info(
        "This module currently provides official research links. "
        "Automated institutional data integration will be developed "
        "separately."
    )