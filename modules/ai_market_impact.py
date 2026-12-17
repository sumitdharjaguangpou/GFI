import json
import re
import requests
import pandas as pd
import streamlit as st

from modules.global_markets import fetch_index_performance
from modules.economic_intelligence import fetch_economic_data, INDICATORS
from modules.market_news import get_news

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"


# ==========================================
# SOURCE DATA — REUSE EXISTING GFI MODULES
# ==========================================

@st.cache_data(ttl=300)
def get_market_snapshot():
    try:
        data = fetch_index_performance()
        return data.copy() if data is not None else pd.DataFrame()
    except Exception as exc:
        print(f"Market snapshot error: {exc}")
        return pd.DataFrame()


@st.cache_data(ttl=1800)
def get_economic_snapshot():
    frames = []
    for indicator_name in ("GDP Growth", "Inflation", "Unemployment"):
        code = INDICATORS.get(indicator_name)
        if not code:
            continue
        try:
            data = fetch_economic_data(code)
            if data is None or data.empty:
                continue
            latest = (
                data.sort_values("Year")
                .groupby("Country", as_index=False)
                .tail(1)
                .copy()
            )
            latest["Indicator"] = indicator_name
            frames.append(latest)
        except Exception as exc:
            print(f"Economic snapshot error ({indicator_name}): {exc}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def get_news_snapshot(limit=24):
    articles, seen = [], set()
    for region in ("Global", "India"):
        try:
            for item in (get_news(region) or []):
                title = str(item.get("title", "")).strip()
                key = re.sub(r"\W+", "", title.lower())
                if not title or key in seen:
                    continue
                seen.add(key)
                articles.append({
                    "region": region,
                    "title": title[:350],
                    "source": str(item.get("source", "Unknown"))[:100],
                    "published": str(item.get("published", "Date unavailable"))[:100],
                })
        except Exception as exc:
            print(f"News snapshot error ({region}): {exc}")
    return articles[:limit]


def build_source_payload():
    market = get_market_snapshot()
    economy = get_economic_snapshot()
    news = get_news_snapshot()

    market_rows = []
    if not market.empty:
        for _, row in market.iterrows():
            price = row.get("Price")
            change = row.get("Change (%)")
            market_rows.append({
                "region": str(row.get("Region", "Unknown")),
                "index": str(row.get("Index", "Unknown")),
                "latest_value": round(float(price), 2) if pd.notna(price) else None,
                "daily_change_percent": round(float(change), 2) if pd.notna(change) else None,
                "data_date": str(row.get("Date", "Unavailable")),
            })

    economic_rows = []
    if not economy.empty:
        for _, row in economy.iterrows():
            value = row.get("Value")
            economic_rows.append({
                "country": str(row.get("Country", "Unknown")),
                "indicator": str(row.get("Indicator", "Unknown")),
                "value": round(float(value), 3) if pd.notna(value) else None,
                "reference_year": int(row.get("Year")),
            })

    payload = {
        "market_indices": market_rows,
        "economic_indicators": economic_rows,
        "financial_news": [
            {"region": x["region"], "headline": x["title"],
             "source": x["source"], "published": x["published"]}
            for x in news
        ],
    }
    return payload, market, economy, news


# ==========================================
# GROQ AI ANALYSIS
# ==========================================

def extract_json(content):
    text = str(content or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("AI response did not contain valid JSON.")
        return json.loads(match.group(0))


def generate_market_impact_analysis(source_payload):
    try:
        api_key = st.secrets.get("GROQ_API_KEY", "")
        model = st.secrets.get("GROQ_MODEL", DEFAULT_MODEL)
    except Exception:
        api_key, model = "", DEFAULT_MODEL

    if not api_key:
        return None, "GROQ_API_KEY is missing from Streamlit Secrets."

    system_prompt = """
You are GFI's evidence-based global market-impact research analyst.
Analyze only the supplied data. Do not invent prices, returns, dates, headlines,
economic readings, events, or causes. Do not claim a headline caused a market
move unless the evidence establishes causation. Use cautious language such as
"may be associated with" or "could have contributed". Distinguish observed
facts from interpretation and scenarios. Economic reporting years can differ.
If evidence is insufficient, say so. Do not give personalized investment advice
or guaranteed predictions.

Return valid JSON only, using exactly this structure:
{
 "market_summary": "Concise summary",
 "key_market_observations": [
  {"observation": "Observed fact", "evidence": "Supporting market data"}
 ],
 "potential_market_drivers": [
  {"driver": "Possible driver", "supporting_evidence": "Supplied evidence",
   "confidence": "Low, Medium, or High"}
 ],
 "macroeconomic_connections": [
  {"country": "Country", "indicator": "Indicator",
   "reading": "Value and year", "possible_market_relevance": "Careful explanation"}
 ],
 "sector_impact": [
  {"sector": "Sector", "potential_impact": "Positive, Negative, Mixed, or Unclear",
   "reason": "Evidence-based explanation"}
 ],
 "risk_assessment": [
  {"risk": "Risk", "why_it_matters": "Explanation",
   "severity": "Low, Moderate, or High"}
 ],
 "market_outlook": {
  "near_term": "Scenario-based outlook, not a prediction",
  "bullish_factors": ["Factor"],
  "bearish_factors": ["Factor"],
  "watchlist": ["Development to monitor"]
 },
 "evidence_limitations": ["Limitation"]
}
Keep the analysis concise, balanced, and specific.
"""

    try:
        response = requests.post(
            GROQ_API_URL,
            headers={"Authorization": f"Bearer {api_key}",
                     "Content-Type": "application/json"},
            json={
                "model": model or DEFAULT_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content":
                     "Analyze this source data:\n" +
                     json.dumps(source_payload, ensure_ascii=False, default=str)},
                ],
                "temperature": 0.2,
                "max_tokens": 4500,
            },
            timeout=90,
        )
        if response.status_code != 200:
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            return None, f"Groq API error ({response.status_code}): {detail}"

        content = response.json()["choices"][0]["message"]["content"]
        return extract_json(content), None
    except requests.Timeout:
        return None, "The AI request timed out. Please try again."
    except (requests.RequestException, KeyError, ValueError, TypeError) as exc:
        return None, f"Unable to generate the AI analysis: {exc}"


# ==========================================
# DISPLAY HELPERS
# ==========================================

def render_findings(items, empty_text="No supported findings were returned."):
    if not items:
        st.caption(empty_text)
        return
    for item in items:
        if isinstance(item, dict):
            title = (item.get("observation") or item.get("driver")
                     or item.get("risk") or item.get("sector") or "Finding")
            detail = (item.get("supporting_evidence") or item.get("why_it_matters")
                      or item.get("reason") or "")
            st.markdown(f"**{title}**")
            if detail:
                st.write(detail)
            tags = [str(item[k]) for k in ("potential_impact", "confidence", "severity")
                    if item.get(k)]
            if tags:
                st.caption(" · ".join(tags))
        else:
            st.markdown(f"- {item}")


def render_market_snapshot(market):
    st.subheader("🌍 Observed Global Market Movements")
    if market.empty:
        st.warning("Global index data is currently unavailable.")
        return
    columns = st.columns(5)
    for i, (_, row) in enumerate(market.iterrows()):
        with columns[i % 5]:
            change = row.get("Change (%)")
            delta = f"{float(change):+.2f}%" if pd.notna(change) else "N/A"
            st.metric(
                str(row.get("Index", "Index")),
                f"{float(row['Price']):,.2f}",
                delta=delta,
                help=f"{row.get('Region', 'N/A')} | Data date: {row.get('Date', 'N/A')}",
            )
    st.caption("Source: Yahoo Finance via GFI's existing global-markets module. "
               "Data availability and timing may vary by exchange.")


def render_economic_snapshot(economy):
    st.subheader("📊 Latest Available Macroeconomic Indicators")
    if economy.empty:
        st.info("World Bank economic observations are currently unavailable.")
        return
    display = economy.copy()
    display["Value"] = display.apply(
        lambda r: f"{r['Value']:.2f}%" if r["Indicator"] in
        ("GDP Growth", "Inflation", "Unemployment") else f"{r['Value']:,.2f}",
        axis=1,
    )
    st.dataframe(display[["Country", "Indicator", "Value", "Year"]],
                 use_container_width=True, hide_index=True)
    st.caption("Source: World Bank Open Data. Latest available reference years "
               "may differ by country and indicator.")


def render_news_snapshot(news):
    st.subheader("📰 Headlines Used in This Analysis")
    if not news:
        st.info("No financial headlines were available.")
        return
    for item in news:
        st.markdown(f"**{item['title']}**")
        st.caption(f"{item['region']} · {item['source']} · {item['published']}")


# ==========================================
# MAIN PAGE
# ==========================================

def render_ai_market_impact():
    st.title("🧠 AI Market Impact Analysis")
    st.caption(
        "Connect observed global index movements, financial headlines, and "
        "macroeconomic indicators to explore possible market drivers."
    )
    st.markdown("---")

    with st.spinner("Collecting market, news, and economic source data..."):
        payload, market, economy, news = build_source_payload()

    render_market_snapshot(market)
    st.markdown("---")
    render_economic_snapshot(economy)
    st.markdown("---")
    render_news_snapshot(news)
    st.markdown("---")

    st.subheader("🔍 AI-Powered Market Impact Report")
    st.warning(
        "AI explanations are interpretations, not verified causal findings. "
        "Market data may be delayed and economic reference periods can differ."
    )

    if not any(payload.values()):
        st.error("No source data is available. Please try again later.")
        return

    if st.button("Generate AI Market Impact Report", type="primary",
                 use_container_width=True, key="gfi_generate_market_impact"):
        with st.spinner("GFI is analyzing the available evidence..."):
            report, error = generate_market_impact_analysis(payload)
        if error:
            st.error(error)
        else:
            st.session_state["gfi_market_impact_report"] = report

    report = st.session_state.get("gfi_market_impact_report")
    if not report:
        st.info("Select **Generate AI Market Impact Report** to create the analysis.")
        return

    st.markdown("### Market Impact Summary")
    st.write(report.get("market_summary", "No summary returned."))

    sections = [
        ("Key Market Observations", "key_market_observations"),
        ("Potential Market Drivers", "potential_market_drivers"),
    ]
    for title, key in sections:
        st.markdown("---")
        st.markdown(f"### {title}")
        render_findings(report.get(key, []))

    st.markdown("---")
    st.markdown("### Macroeconomic Connections")
    macro = report.get("macroeconomic_connections", [])
    if macro:
        for item in macro:
            st.markdown(f"**{item.get('country', 'Country')} — "
                        f"{item.get('indicator', 'Indicator')}**")
            st.write(f"Reading: {item.get('reading', 'N/A')}  \n"
                     f"Possible relevance: {item.get('possible_market_relevance', 'N/A')}")
    else:
        st.caption("No meaningful macroeconomic connection was identified.")

    for title, key in [
        ("Sector Impact Assessment", "sector_impact"),
        ("Risk Assessment", "risk_assessment"),
    ]:
        st.markdown("---")
        st.markdown(f"### {title}")
        render_findings(report.get(key, []))

    st.markdown("---")
    st.markdown("### Near-Term Market Outlook")
    outlook = report.get("market_outlook", {})
    if isinstance(outlook, dict):
        st.write(outlook.get("near_term", "No outlook returned."))
        left, right = st.columns(2)
        with left:
            st.markdown("**Potential bullish factors**")
            render_findings(outlook.get("bullish_factors", []))
        with right:
            st.markdown("**Potential bearish factors**")
            render_findings(outlook.get("bearish_factors", []))
        st.markdown("**Developments to monitor**")
        render_findings(outlook.get("watchlist", []))

    st.markdown("---")
    st.markdown("### Evidence Limitations")
    render_findings(report.get("evidence_limitations", []),
                    "No additional limitations were returned.")

    st.caption(
        "GFI combines Yahoo Finance index data, World Bank Open Data, and RSS "
        "headlines. AI-generated analysis is informational, not personalized "
        "investment advice."
    )
