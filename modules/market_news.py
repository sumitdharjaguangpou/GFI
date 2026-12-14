import streamlit as st
import feedparser


# ---------------- NEWS FEEDS ----------------

NEWS_FEEDS = {
    "Global": [
        "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
    ],

    "India": [
        "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "https://www.moneycontrol.com/rss/marketreports.xml",
    ],

    "Crypto": [
        "https://www.coindesk.com/arc/outboundfeeds/rss/",
        "https://cointelegraph.com/rss",
    ]
}


# ---------------- FETCH NEWS ----------------

@st.cache_data(ttl=300)
def get_news(category):

    articles = []

    for url in NEWS_FEEDS.get(category, []):

        try:
            feed = feedparser.parse(url)

            for entry in feed.entries[:15]:

                articles.append({
                    "title": entry.get("title", "Untitled"),
                    "link": entry.get("link", "#"),
                    "published": entry.get(
                        "published",
                        "Publication date unavailable"
                    ),
                    "source": feed.feed.get(
                        "title",
                        "News source"
                    )
                })

        except Exception:
            continue

    return articles


# ---------------- DISPLAY NEWS ----------------

def display_news(category):

    articles = get_news(category)

    if not articles:
        st.warning(
            "News is temporarily unavailable. "
            "Please try again later."
        )
        return

    for article in articles:

        st.markdown(
            f"""
            <div class="news-card">
                <a href="{article['link']}" target="_blank">
                    {article['title']}
                </a>
                <p class="small-text">
                    {article['source']} |
                    {article['published']}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


# ---------------- GLOBAL MARKET NEWS ----------------

def render_global_market_news():

    st.title("🌎 Global Market News")

    st.write(
        "Latest international financial and stock market headlines."
    )

    display_news("Global")


# ---------------- INDIAN MARKET NEWS ----------------

def render_indian_market_news():

    st.title("🇮🇳 Indian Market Intelligence")

    st.write(
        "Indian stock market and financial headlines."
    )

    display_news("India")
    
    
    # ==========================================
# GLOBAL MARKET NEWS PAGE
# ==========================================

def render_global_news():

    st.title("🌎 Global Market News")

    st.write(
        "Explore the latest international financial "
        "news, stock market developments and global "
        "economic updates."
    )

    st.markdown("---")

    display_news("Global")


# ==========================================
# INDIAN MARKET NEWS PAGE
# ==========================================

def render_indian_news():

    st.title("🇮🇳 Indian Market Intelligence")

    st.write(
        "Explore Indian stock market developments, "
        "financial headlines and important market updates."
    )

    st.markdown("---")

    display_news("India")