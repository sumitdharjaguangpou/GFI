import streamlit as st
import requests
import pandas as pd

from modules.market_news import display_news


# ==========================================
# FETCH CRYPTOCURRENCY MARKET DATA
# ==========================================

@st.cache_data(ttl=300)
def get_crypto():

    url = "https://api.coingecko.com/api/v3/coins/markets"

    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 15,
        "page": 1,
        "sparkline": "false"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return pd.DataFrame(data)

    except Exception as e:

        print(f"Crypto API Error: {e}")

        return pd.DataFrame()


# ==========================================
# CRYPTOCURRENCY INTELLIGENCE PAGE
# ==========================================

def render_crypto():

    st.title("₿ Cryptocurrency Intelligence")

    st.write(
        "Explore cryptocurrency market performance, "
        "market capitalisation, trading volume and "
        "the latest cryptocurrency news."
    )

    st.markdown("---")

    # FETCH DATA

    with st.spinner("Loading cryptocurrency market data..."):

        crypto_data = get_crypto()

    # MARKET OVERVIEW

    st.subheader("🌐 Cryptocurrency Market Overview")

    if not crypto_data.empty:

        display_columns = [
            "market_cap_rank",
            "name",
            "symbol",
            "current_price",
            "price_change_percentage_24h",
            "market_cap",
            "total_volume"
        ]

        available_columns = [
            column
            for column in display_columns
            if column in crypto_data.columns
        ]

        display_data = crypto_data[available_columns].copy()

        # FORMAT SYMBOLS

        if "symbol" in display_data.columns:

            display_data["symbol"] = (
                display_data["symbol"]
                .str.upper()
            )

        # RENAME COLUMNS

        display_data = display_data.rename(
            columns={
                "market_cap_rank": "Rank",
                "name": "Cryptocurrency",
                "symbol": "Symbol",
                "current_price": "Price (USD)",
                "price_change_percentage_24h": "24H Change (%)",
                "market_cap": "Market Cap (USD)",
                "total_volume": "24H Volume (USD)"
            }
        )

        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Market data is provided by CoinGecko. "
            "Prices and other figures may be delayed."
        )

    else:

        st.warning(
            "Cryptocurrency market data is temporarily unavailable. "
            "Please try again later."
        )

    # CRYPTO NEWS

    st.markdown("---")

    st.subheader("📰 Latest Cryptocurrency News")

    display_news("Crypto")