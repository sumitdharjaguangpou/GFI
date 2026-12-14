import streamlit as st
import requests
import json
import re

from modules.market_news import get_news


# =====================================================
# CONFIGURATION
# =====================================================

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

DEFAULT_MODEL = "llama-3.3-70b-versatile"


# =====================================================
# NEWS COLLECTION
# =====================================================

@st.cache_data(ttl=300)
def collect_market_news():

    articles = []

    categories = ["Global", "India"]

    for category in categories:

        try:
            news = get_news(category)

            for article in news:

                title = article.get("title", "").strip()

                if not title:
                    continue

                articles.append({
                    "title": title,
                    "link": article.get("link", ""),
                    "published": article.get("published", ""),
                    "source": article.get("source", "Unknown"),
                    "category": category
                })

        except Exception:
            continue

    return articles


# =====================================================
# REMOVE DUPLICATE NEWS
# =====================================================

def remove_duplicate_news(articles):

    unique_articles = []
    seen_titles = set()

    for article in articles:

        title = article["title"].lower()

        normalized_title = re.sub(
            r"[^a-z0-9]",
            "",
            title
        )

        if normalized_title in seen_titles:
            continue

        seen_titles.add(normalized_title)
        unique_articles.append(article)

    return unique_articles


# =====================================================
# NEWS CATEGORIZATION
# =====================================================

def categorize_news(title):

    title = title.lower()

    categories = {

        "Central Banks & Interest Rates": [
            "federal reserve", "fed", "interest rate",
            "rate cut", "rate hike", "central bank",
            "rbi", "monetary policy"
        ],

        "Inflation & Economy": [
            "inflation", "cpi", "gdp", "recession",
            "economic growth", "unemployment",
            "economic data"
        ],

        "Stock Markets": [
            "stock market", "shares", "equities",
            "nifty", "sensex", "nasdaq",
            "s&p 500", "dow jones", "market rally"
        ],

        "Corporate & Earnings": [
            "earnings", "quarterly results",
            "revenue", "profit", "corporate",
            "ipo", "merger", "acquisition"
        ],

        "Commodities & Currencies": [
            "gold", "silver", "crude oil",
            "oil prices", "dollar", "forex",
            "currency", "rupee"
        ],

        "Technology & AI": [
            "artificial intelligence", "technology",
            "semiconductor", "chip", "nvidia",
            "ai stocks"
        ],

        "Cryptocurrency": [
            "bitcoin", "ethereum", "crypto",
            "cryptocurrency", "blockchain"
        ]
    }

    for category, keywords in categories.items():

        if any(keyword in title for keyword in keywords):
            return category

    return "Other Financial News"


# =====================================================
# PREPARE NEWS FOR AI
# =====================================================

def prepare_news_for_ai(articles, limit=30):

    prepared = []

    for article in articles[:limit]:

        prepared.append({

            "title": article["title"],

            "source": article["source"],

            "region": article["category"],

            "topic": categorize_news(article["title"])

        })

    return prepared


# =====================================================
# GROQ AI ANALYSIS
# =====================================================

def analyze_market_sentiment(articles):

    api_key = st.secrets.get("GROQ_API_KEY", "")

    if not api_key:

        return {
            "error": (
                "Groq API key is missing. "
                "Configure GROQ_API_KEY in Streamlit Secrets."
            )
        }

    if not articles:

        return {
            "error": "No financial news articles are available."
        }

    model = st.secrets.get(
        "GROQ_MODEL",
        DEFAULT_MODEL
    )

    news_data = prepare_news_for_ai(articles)

    prompt = f"""
You are a professional global financial market intelligence analyst.

Analyze the following recent financial news headlines.

NEWS:
{json.dumps(news_data, ensure_ascii=False)}

Provide a structured analysis in valid JSON.

Use this exact structure:

{{
    "market_sentiment": "Bullish, Bearish, or Neutral",
    "sentiment_score": 50,
    "confidence": "Low, Medium, or High",
    "market_summary": "A concise overall market summary.",
    "key_observations": [
        "Observation 1",
        "Observation 2",
        "Observation 3"
    ],
    "sector_outlook": [
        {{
            "sector": "Sector name",
            "outlook": "Positive, Negative, or Neutral",
            "reason": "Brief explanation"
        }}
    ],
    "potential_opportunities": [
        "Potential opportunity 1",
        "Potential opportunity 2"
    ],
    "market_risks": [
        "Potential risk 1",
        "Potential risk 2"
    ],
    "india_outlook": "Brief Indian market outlook.",
    "global_outlook": "Brief global market outlook."
}}

IMPORTANT RULES:

1. Sentiment score must be between 0 and 100.
2. 0 means extremely bearish.
3. 50 means neutral.
4. 100 means extremely bullish.
5. Do not invent economic statistics or market prices.
6. Use only information supported by the headlines.
7. Clearly identify uncertainty.
8. Do not present speculation as confirmed facts.
9. If the headlines are insufficient, explain the limitation.
10. Return valid JSON only.
"""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {

        "model": model,

        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an expert financial market "
                    "intelligence analyst."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        "temperature": 0.3,

        "max_tokens": 2500,

        "response_format": {
            "type": "json_object"
        }
    }

    try:

        response = requests.post(
            GROQ_API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        content = result["choices"][0]["message"]["content"]

        return json.loads(content)

    except requests.exceptions.HTTPError:

        return {
            "error": (
                f"Groq API error ({response.status_code}): "
                f"{response.text[:500]}"
            )
        }

    except requests.exceptions.RequestException as error:

        return {
            "error": f"Connection error: {error}"
        }

    except (ValueError, KeyError, IndexError):

        return {
            "error": "Unable to process the AI response."
        }


# =====================================================
# DISPLAY SENTIMENT
# =====================================================

def display_sentiment(result):

    sentiment = result.get(
        "market_sentiment",
        "Neutral"
    )

    score = result.get(
        "sentiment_score",
        50
    )

    confidence = result.get(
        "confidence",
        "Low"
    )

    sentiment_colors = {

        "Bullish": "🟢",

        "Bearish": "🔴",

        "Neutral": "🟡"
    }

    icon = sentiment_colors.get(
        sentiment,
        "⚪"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Market Sentiment",
            f"{icon} {sentiment}"
        )

    with col2:

        st.metric(
            "Sentiment Score",
            f"{score}/100"
        )

    with col3:

        st.metric(
            "AI Confidence",
            confidence
        )

    st.progress(
        max(0, min(100, score)) / 100
    )


# =====================================================
# MAIN AI MARKET INTELLIGENCE PAGE
# =====================================================

def render_ai_market_intelligence():

    st.title("🌍 AI-Powered Market Intelligence")

    st.write(
        "AI-driven analysis of global financial news, "
        "market sentiment, economic developments "
        "and potential investment risks."
    )

    st.markdown("---")

    # ---------------------------------------------
    # COLLECT NEWS
    # ---------------------------------------------

    with st.spinner("Collecting global financial news..."):

        articles = collect_market_news()

        articles = remove_duplicate_news(articles)

    if not articles:

        st.warning(
            "No financial news is currently available. "
            "Please try again later."
        )

        return

    # ---------------------------------------------
    # NEWS STATISTICS
    # ---------------------------------------------

    global_count = sum(
        1 for article in articles
        if article["category"] == "Global"
    )

    india_count = sum(
        1 for article in articles
        if article["category"] == "India"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Headlines",
        len(articles)
    )

    col2.metric(
        "Global Headlines",
        global_count
    )

    col3.metric(
        "Indian Headlines",
        india_count
    )

    st.markdown("---")

    # ---------------------------------------------
    # AI ANALYSIS BUTTON
    # ---------------------------------------------

    st.subheader("🤖 AI Market Analysis")

    if st.button(
        "Generate AI Market Intelligence",
        use_container_width=True
    ):

        with st.spinner(
            "AI is analyzing financial news and market sentiment..."
        ):

            result = analyze_market_sentiment(articles)

            st.session_state["gfi_ai_market_analysis"] = result

    result = st.session_state.get(
        "gfi_ai_market_analysis"
    )

    if result:

        if "error" in result:

            st.error(result["error"])

        else:

            # SENTIMENT

            st.subheader("Overall Market Sentiment")

            display_sentiment(result)

            st.markdown("---")

            # MARKET SUMMARY

            st.subheader("📊 AI Market Summary")

            st.write(
                result.get(
                    "market_summary",
                    "Summary unavailable."
                )
            )

            # KEY OBSERVATIONS

            st.subheader("🔎 Key Market Observations")

            for observation in result.get(
                "key_observations",
                []
            ):

                st.markdown(f"- {observation}")

            st.markdown("---")

            # SECTOR OUTLOOK

            st.subheader("🏭 Sector Outlook")

            sector_data = result.get(
                "sector_outlook",
                []
            )

            if sector_data:

                st.dataframe(
                    sector_data,
                    use_container_width=True,
                    hide_index=True
                )

            # OPPORTUNITIES

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("🟢 Potential Opportunities")

                for item in result.get(
                    "potential_opportunities",
                    []
                ):

                    st.markdown(f"- {item}")

            with col2:

                st.subheader("🔴 Potential Risks")

                for item in result.get(
                    "market_risks",
                    []
                ):

                    st.markdown(f"- {item}")

            st.markdown("---")

            # REGIONAL OUTLOOK

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("🇮🇳 India Outlook")

                st.write(
                    result.get(
                        "india_outlook",
                        "Unavailable."
                    )
                )

            with col2:

                st.subheader("🌎 Global Outlook")

                st.write(
                    result.get(
                        "global_outlook",
                        "Unavailable."
                    )
                )

    st.markdown("---")

    # ---------------------------------------------
    # NEWS HEADLINES
    # ---------------------------------------------

    st.subheader("📰 Financial News Feed")

    selected_region = st.selectbox(
        "Select Region",
        ["All", "Global", "India"]
    )

    filtered_articles = articles

    if selected_region != "All":

        filtered_articles = [
            article for article in articles
            if article["category"] == selected_region
        ]

    for article in filtered_articles:

        topic = categorize_news(
            article["title"]
        )

        st.markdown(
            f"""
            <div style="
                padding: 14px;
                border: 1px solid rgba(128,128,128,0.25);
                border-radius: 8px;
                margin-bottom: 10px;
            ">
                <a href="{article['link']}"
                   target="_blank"
                   style="font-weight:600; text-decoration:none;">
                    {article['title']}
                </a>
                <div style="
                    font-size:12px;
                    opacity:0.7;
                    margin-top:7px;
                ">
                    {article['source']} |
                    {article['category']} |
                    {topic}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.caption(
        "AI analysis is generated from available news headlines. "
        "It is informational and should not be treated as "
        "personalized investment advice."
    )