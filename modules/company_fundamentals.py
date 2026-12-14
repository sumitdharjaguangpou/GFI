
import streamlit as st
import yfinance as yf


def render_company_fundamentals():

    st.title("🏢 Company Fundamentals")

    st.write(
        "Explore company valuation, profitability, "
        "financial strength and historical performance."
    )

    symbol = st.text_input(
        "Enter Stock Symbol",
        placeholder="Example: RELIANCE.NS, TCS.NS, AAPL",
        key="fundamentals_symbol"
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