import streamlit as st
import requests
import feedparser


# ---------------- FETCH COMPANY NEWS ----------------

@st.cache_data(ttl=300)
def get_company_news(company):

    url = "https://news.google.com/rss/search"

    params = {
        "q": company + " stock market",
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        articles = []

        for entry in feed.entries[:25]:

            articles.append({
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", "#"),
                "published": entry.get(
                    "published",
                    "Publication date unavailable"
                )
            })

        return articles

    except Exception:
        return []


# ---------------- DISPLAY COMPANY NEWS ----------------

def render_company_news():

    st.title("🏢 Company News Intelligence")

    st.write(
        "Search for the latest financial news, "
        "stock market developments and company-related updates."
    )

    st.markdown("---")

    company = st.text_input(
        "Enter company name",
        placeholder="Example: Reliance Industries, TCS, Infosys",
        key="company_news_search"
    )

    if st.button("Search Company News", type="primary"):

        if company.strip():

            with st.spinner("Searching company news..."):

                articles = get_company_news(company.strip())

            st.subheader(f"News about {company.strip()}")

            if articles:

                st.success(
                    f"Found {len(articles)} news articles."
                )

                for article in articles:

                    st.markdown(
                        f"""
                        <div class="news-card">
                            <a href="{article['link']}" target="_blank">
                                {article['title']}
                            </a>

                            <p class="small-text">
                                {article['published']}
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:

                st.info(
                    "No news articles found. "
                    "Try another company name."
                )

        else:

            st.warning("Please enter a company name.")