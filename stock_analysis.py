import streamlit as st
import yfinance as yf
import plotly.graph_objects as go


def render_stock_analysis():

    st.title("📈 Stock & Market Analysis")

    st.write(
        "Analyse Indian and international stocks "
        "using historical market data."
    )

    col1, col2 = st.columns([3, 1])

    with col1:
        symbol = st.text_input(
            "Enter Stock Symbol",
            placeholder="Example: RELIANCE.NS, TCS.NS, AAPL",
            key="stock_analysis_symbol"
        )

    with col2:
        period = st.selectbox(
            "Historical Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            index=3,
            key="stock_analysis_period"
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

                        previous_price = (
                            float(data["Close"].iloc[-2])
                            if len(data) > 1
                            else current_price
                        )

                        change = current_price - previous_price

                        change_percent = (
                            (change / previous_price) * 100
                            if previous_price else 0
                        )

                        st.subheader(f"Analysis: {symbol}")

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

                        st.subheader("Historical Price Chart")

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

                        st.subheader("Historical Market Data")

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