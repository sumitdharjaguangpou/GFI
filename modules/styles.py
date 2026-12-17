"""
GFI global theme  ->  modules/styles.py

Compact, institutional-grade theme for the whole Streamlit app.
All colours, radii, spacing, type and elevation values are tokens in :root.

AI Market Impact Analysis usage (escape model output before inserting it):

    import html
    st.markdown(
        '<div class="gfi-insight gfi-insight--negative">'
        '<div class="gfi-insight-head">'
        '<span class="gfi-insight-title">Crude oil spike</span>'
        '<span class="gfi-badge gfi-badge--negative">Negative</span>'
        '</div>'
        f'<div class="gfi-insight-body">{html.escape(analysis_text)}</div>'
        '<div class="gfi-insight-meta">AI-generated analysis</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    Variants: positive, negative, neutral.

Metrics where a rise is bad (for example VIX): put them in
st.container(key="inverse_vix") so the up/down colours are swapped.
"""

import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* =====================================================
   DESIGN TOKENS
===================================================== */
:root {
    --navy-950: #08111F;
    --navy-900: #0B1B33;
    --navy-800: #112544;
    --navy-700: #17325C;

    --blue-700: #1E40AF;
    --blue-600: #1D4ED8;
    --blue-500: #2563EB;
    --blue-400: #60A5FA;
    --blue-100: #DBEAFE;
    --blue-50:  #EFF6FF;

    --bg:            #F3F6FB;
    --surface:       #FFFFFF;
    --surface-alt:   #F8FAFC;
    --border:        #E2E8F0;
    --border-strong: #CBD5E1;
    --scroll-hover:  #94A3B8;

    --text-strong: #0F172A;
    --text:        #334155;
    --text-muted:  #526077;

    --on-dark:       #FFFFFF;
    --on-dark-soft:  #D6E0EE;
    --on-dark-muted: #9FB3CF;
    --line-on-dark:  rgba(255, 255, 255, .12);
    --fill-on-dark:  rgba(255, 255, 255, .07);
    --active-on-dark: rgba(37, 99, 235, .30);

    --up:        #047857;
    --up-bg:     #ECFDF5;
    --down:      #B91C1C;
    --down-bg:   #FEF2F2;
    --flat:      #475569;
    --flat-bg:   #F1F5F9;

    --space-1: .25rem;
    --space-2: .5rem;
    --space-3: .75rem;
    --space-4: 1rem;
    --space-5: 1.25rem;
    --space-6: 1.75rem;
    --gap: .7rem;

    --fs-2xs: .68rem;
    --fs-xs:  .74rem;
    --fs-sm:  .84rem;
    --fs-md:  .95rem;
    --fs-lg:  1.15rem;
    --fs-xl:  1.3rem;
    --fs-2xl: 1.6rem;

    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-pill: 999px;

    --shadow-xs: 0 1px 2px rgba(15, 23, 42, .05);
    --shadow-sm: 0 2px 6px -1px rgba(15, 23, 42, .09);
    --shadow-md: 0 8px 20px -8px rgba(15, 23, 42, .20);
    --shadow-header: 0 10px 24px -12px rgba(8, 17, 31, .55);
    --ring:      0 0 0 3px rgba(37, 99, 235, .35);
    --glow:      rgba(96, 165, 250, .22);

    --ease: .16s ease;
    --font: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
}


/* =====================================================
   GLOBAL
===================================================== */
html, body, .stApp {
    font-family: var(--font);
    -webkit-font-smoothing: antialiased;
}

.stApp { background: var(--bg); color: var(--text); }

.main .block-container,
[data-testid="stMainBlockContainer"] {
    padding: 2.6rem var(--space-6) var(--space-5) var(--space-6) !important;
    max-width: 1680px;
}

header[data-testid="stHeader"] {
    background: transparent;
    height: 2.5rem;
    min-height: 0;
}

#MainMenu, footer { visibility: hidden; }

[data-testid="stVerticalBlock"] { gap: var(--gap); }

hr { border: none !important; border-top: 1px solid var(--border) !important; margin: var(--space-3) 0 !important; }

::selection { background: var(--blue-100); color: var(--navy-900); }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: var(--radius-pill); }
::-webkit-scrollbar-thumb:hover { background: var(--scroll-hover); }


/* =====================================================
   TYPOGRAPHY
===================================================== */
h1, h2, h3, h4 {
    font-family: var(--font) !important;
    color: var(--text-strong) !important;
    letter-spacing: -.02em;
    margin: 0 !important;
    padding: 0 0 .35rem 0 !important;
}
h1 { font-size: var(--fs-2xl) !important; font-weight: 800 !important; }
h2 { font-size: var(--fs-xl) !important;  font-weight: 700 !important; }
h3 { font-size: var(--fs-lg) !important;  font-weight: 700 !important; }
h4 { font-size: var(--fs-md) !important;  font-weight: 600 !important; }

h1 a, h2 a, h3 a, h4 a,
[data-testid="stHeaderActionElements"] { display: none !important; }

p, li, label { color: var(--text); line-height: 1.55; }
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
small { color: var(--text-muted) !important; }
a { color: var(--blue-600); text-decoration: none; }
a:hover { color: var(--blue-700); text-decoration: underline; }
a:focus-visible { outline: none; box-shadow: var(--ring); border-radius: var(--radius-sm); }


/* =====================================================
   SIDEBAR
   Only text is recoloured, so inputs keep their own colours.
===================================================== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--navy-900) 0%, var(--navy-950) 100%);
    border-right: 1px solid var(--line-on-dark);
}
[data-testid="stSidebar"] > div:first-child { padding-top: var(--space-2); }

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stCheckbox"] p,
[data-testid="stSidebar"] [role="radiogroup"] p,
[data-testid="stSidebar"] [data-testid="stSliderTickBar"],
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] { color: var(--on-dark-soft); }

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: var(--on-dark) !important; }
[data-testid="stSidebar"] a { color: var(--blue-400); }
[data-testid="stSidebar"] hr { border-top: 1px solid var(--line-on-dark) !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: var(--on-dark-muted) !important; }
[data-testid="stSidebar"] [data-testid="stAlert"] p { color: inherit; }
[data-testid="stSidebar"] [data-testid="stExpander"] {
    background: var(--fill-on-dark);
    border-color: var(--line-on-dark) !important;
    box-shadow: none;
}

.gfi-side-brand {
    display: flex; align-items: center; gap: var(--space-3);
    padding: var(--space-1) var(--space-1) var(--space-3) var(--space-1);
    margin-bottom: var(--space-2);
    border-bottom: 1px solid var(--line-on-dark);
}
.gfi-side-brand .mark {
    width: 34px; height: 34px; border-radius: var(--radius-md);
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--blue-600), var(--blue-500));
    box-shadow: 0 0 0 3px var(--glow);
    color: var(--on-dark); font-weight: 800; font-size: var(--fs-sm); letter-spacing: .02em;
}
.gfi-side-brand .name { font-weight: 800; font-size: 1rem; color: var(--on-dark); line-height: 1.1; }
.gfi-side-brand .tag  { font-size: var(--fs-2xs); color: var(--on-dark-muted); letter-spacing: .04em; }

/* Navigation as a menu (no radio dots) */
[data-testid="stSidebar"] [role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%;
    padding: 7px 12px;
    border-radius: var(--radius-sm);
    border-left: 3px solid transparent;
    cursor: pointer;
    transition: background-color var(--ease), border-color var(--ease);
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: var(--fill-on-dark);
    border-left-color: var(--on-dark-muted);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--active-on-dark);
    border-left-color: var(--blue-400);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
    color: var(--on-dark); font-weight: 600;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:focus-visible) {
    outline: 2px solid var(--blue-400);
    outline-offset: -2px;
}
[data-testid="stSidebar"] [role="radiogroup"] label p { font-size: var(--fs-sm); margin: 0; }


/* =====================================================
   GFI HEADER BAR
===================================================== */
.gfi-header {
    display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
    padding: var(--space-3) var(--space-4);
    background:
        radial-gradient(120% 180% at 100% 0%, var(--glow) 0%, transparent 55%),
        linear-gradient(100deg, var(--navy-950) 0%, var(--navy-700) 100%);
    border: 1px solid var(--line-on-dark);
    border-bottom: 2px solid var(--blue-500);
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-header);
}
.gfi-header .brand { display: flex; align-items: center; gap: var(--space-3); min-width: 0; }
.gfi-header .mark {
    flex: 0 0 auto;
    width: 40px; height: 40px; border-radius: var(--radius-md);
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--blue-600), var(--blue-500));
    box-shadow: 0 0 0 3px var(--glow);
    color: var(--on-dark); font-weight: 800; font-size: var(--fs-md); letter-spacing: .02em;
}
.gfi-header .title { margin: 0; font-size: var(--fs-xl); font-weight: 800; color: var(--on-dark); letter-spacing: -.015em; line-height: 1.15; }
.gfi-header .subtitle { margin: 0; font-size: var(--fs-2xs); font-weight: 500; color: var(--on-dark-muted); letter-spacing: .12em; text-transform: uppercase; }
.gfi-header .clock {
    text-align: right; flex: 0 0 auto;
    padding-left: var(--space-4);
    border-left: 1px solid var(--line-on-dark);
}
.gfi-header .clock .date { font-size: var(--fs-xs); color: var(--on-dark-soft); line-height: 1.2; }
.gfi-header .clock .time {
    font-size: var(--fs-lg); font-weight: 700; color: var(--on-dark);
    font-variant-numeric: tabular-nums; line-height: 1.2;
}
.gfi-header .clock .tz { font-size: var(--fs-2xs); color: var(--on-dark-muted); font-weight: 600; margin-left: var(--space-1); }


/* =====================================================
   SECTION HEADINGS
===================================================== */
.gfi-section {
    display: flex; align-items: baseline; justify-content: space-between; gap: var(--space-3);
    margin: .35rem 0 0 0;
    padding-bottom: .4rem;
    border-bottom: 1px solid var(--border);
}
.gfi-section .label {
    font-size: var(--fs-xs); font-weight: 700; color: var(--navy-800);
    text-transform: uppercase; letter-spacing: .1em;
    display: flex; align-items: center; gap: var(--space-2);
}
.gfi-section .label::before {
    content: ""; width: 3px; height: 1em; border-radius: 2px; background: var(--blue-500);
}
.gfi-section .hint { font-size: var(--fs-xs); color: var(--text-muted); text-align: right; }


/* =====================================================
   MARKET CARDS  (st.metric)
===================================================== */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--border-strong);
    border-radius: var(--radius-md);
    padding: .6rem .8rem;
    box-shadow: var(--shadow-xs);
    transition: box-shadow var(--ease), transform var(--ease);
}
[data-testid="stMetric"]:hover { box-shadow: var(--shadow-md); transform: translateY(-1px); }

[data-testid="stMetricLabel"] { margin-bottom: 0; }
[data-testid="stMetricLabel"] p, [data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
    font-size: var(--fs-2xs) !important; font-weight: 600 !important;
    text-transform: uppercase; letter-spacing: .07em;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
[data-testid="stMetricValue"] {
    color: var(--text-strong) !important;
    font-size: var(--fs-xl) !important; font-weight: 800 !important;
    letter-spacing: -.025em; line-height: 1.25;
    font-variant-numeric: tabular-nums;
}
[data-testid="stMetricDelta"] {
    font-size: var(--fs-xs) !important; font-weight: 700 !important;
    font-variant-numeric: tabular-nums;
}

/* Up / down colouring, keyed on the delta arrow */
[data-testid="stMetric"]:has([data-testid="stMetricDeltaIcon-Up"])   { border-top-color: var(--up); }
[data-testid="stMetric"]:has([data-testid="stMetricDeltaIcon-Down"]) { border-top-color: var(--down); }
[data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Up"]) {
    color: var(--up) !important; background: var(--up-bg) !important;
}
[data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Down"]) {
    color: var(--down) !important; background: var(--down-bg) !important;
}
[data-testid="stMetricDelta"]:has([data-testid^="stMetricDeltaIcon"]) svg { fill: currentColor; color: inherit; }

/* Inverse metrics: st.container(key="inverse_...") */
[class*="st-key-inverse"] [data-testid="stMetric"]:has([data-testid="stMetricDeltaIcon-Up"])   { border-top-color: var(--down); }
[class*="st-key-inverse"] [data-testid="stMetric"]:has([data-testid="stMetricDeltaIcon-Down"]) { border-top-color: var(--up); }
[class*="st-key-inverse"] [data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Up"]) {
    color: var(--down) !important; background: var(--down-bg) !important;
}
[class*="st-key-inverse"] [data-testid="stMetricDelta"]:has([data-testid="stMetricDeltaIcon-Down"]) {
    color: var(--up) !important; background: var(--up-bg) !important;
}

/* Responsive grid: metric rows wrap into equal-width cards */
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]),
[data-testid="stHorizontalBlock"]:has(> [data-testid="column"] [data-testid="stMetric"]) {
    flex-wrap: wrap !important;
    gap: var(--gap) !important;
}
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"]:has(> [data-testid="column"] [data-testid="stMetric"]) > [data-testid="column"] {
    flex: 1 1 128px !important;
    width: auto !important;
    min-width: 128px !important;
}


/* =====================================================
   NEWS TERMINAL
===================================================== */
.news-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--blue-500);
    border-radius: var(--radius-sm);
    padding: var(--space-3) .85rem;
    margin: 0 0 var(--space-2) 0;
    box-shadow: var(--shadow-xs);
    transition: border-color var(--ease), box-shadow var(--ease), background-color var(--ease);
    overflow: hidden;
}
.news-card:hover, .news-card:focus-within {
    background: var(--blue-50);
    border-color: var(--border-strong);
    border-left-color: var(--blue-700);
    box-shadow: var(--shadow-sm);
}

.news-card a, .news-card .headline {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
    overflow-wrap: anywhere;
    word-break: break-word;
    color: var(--text-strong) !important;
    font-size: var(--fs-sm); font-weight: 600; line-height: 1.45;
    text-decoration: none;
}
.news-card a:hover { color: var(--blue-600) !important; text-decoration: none; }

.news-card .nc-meta, .small-text {
    margin-top: var(--space-2);
    color: var(--text-muted) !important;
    font-size: var(--fs-2xs); font-weight: 500;
    letter-spacing: .02em;
}
.news-card .nc-meta { padding-top: var(--space-1); border-top: 1px solid var(--border); }

[data-testid="stHorizontalBlock"]:has(.gfi-news-row) { align-items: flex-start; }
@media (max-width: 900px) {
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) { flex-wrap: wrap !important; }
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) > [data-testid="column"] {
        flex: 1 1 100% !important; width: 100% !important; min-width: 100% !important;
    }
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: var(--radius-md);
    border-color: var(--border);
    background: var(--surface-alt);
}


/* =====================================================
   AI MARKET IMPACT
===================================================== */
.gfi-insight {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--flat);
    border-radius: var(--radius-md);
    padding: var(--space-3) var(--space-4);
    margin-bottom: var(--space-2);
    box-shadow: var(--shadow-xs);
}
.gfi-insight--positive { border-left-color: var(--up); }
.gfi-insight--negative { border-left-color: var(--down); }
.gfi-insight--neutral  { border-left-color: var(--flat); }
.gfi-insight-head {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: var(--space-2);
    margin-bottom: var(--space-2);
}
.gfi-insight-title { font-size: var(--fs-md); font-weight: 700; color: var(--text-strong); }
.gfi-insight-body { font-size: var(--fs-sm); line-height: 1.6; color: var(--text); white-space: pre-wrap; overflow-wrap: anywhere; }
.gfi-insight-meta { margin-top: var(--space-2); font-size: var(--fs-2xs); color: var(--text-muted); }

.gfi-badge {
    display: inline-flex; align-items: center; gap: var(--space-1);
    padding: .15rem .6rem;
    border: 1px solid currentColor;
    border-radius: var(--radius-pill);
    font-size: var(--fs-2xs); font-weight: 700;
    text-transform: uppercase; letter-spacing: .06em;
}
.gfi-badge--positive { color: var(--up);   background: var(--up-bg); }
.gfi-badge--negative { color: var(--down); background: var(--down-bg); }
.gfi-badge--neutral  { color: var(--flat); background: var(--flat-bg); }


/* =====================================================
   COMMON WIDGETS
===================================================== */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    background: var(--surface); color: var(--text-strong) !important;
    border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    padding: .38rem .95rem; font-weight: 600; font-size: var(--fs-sm);
    box-shadow: var(--shadow-xs);
    transition: background-color var(--ease), border-color var(--ease), color var(--ease);
}
.stButton > button p, .stDownloadButton > button p, .stFormSubmitButton > button p { color: inherit; }
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
    border-color: var(--blue-500); color: var(--blue-600) !important; background: var(--blue-50);
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"],
.stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(180deg, var(--blue-500) 0%, var(--blue-600) 100%);
    color: var(--on-dark) !important; border: 1px solid var(--blue-600);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background: var(--blue-700); color: var(--on-dark) !important; border-color: var(--blue-700);
}
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
.stFormSubmitButton > button:focus-visible { outline: none; box-shadow: var(--ring); }

/* Sidebar buttons */
[data-testid="stSidebar"] .stButton > button,
[data-testid="stSidebar"] .stDownloadButton > button,
[data-testid="stSidebar"] .stFormSubmitButton > button {
    background: var(--fill-on-dark); color: var(--on-dark) !important;
    border-color: var(--line-on-dark);
}
[data-testid="stSidebar"] .stButton > button:hover,
[data-testid="stSidebar"] .stDownloadButton > button:hover,
[data-testid="stSidebar"] .stFormSubmitButton > button:hover {
    background: var(--active-on-dark); border-color: var(--blue-400);
}
[data-testid="stSidebar"] .stButton > button p,
[data-testid="stSidebar"] .stDownloadButton > button p,
[data-testid="stSidebar"] .stFormSubmitButton > button p { color: inherit; }

.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea,
.stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
    background: var(--surface) !important; color: var(--text-strong) !important;
    border: 1px solid var(--border-strong) !important; border-radius: var(--radius-sm) !important;
    transition: border-color var(--ease), box-shadow var(--ease);
}
.stTextInput input:focus, .stNumberInput input:focus, .stDateInput input:focus, .stTextArea textarea:focus,
.stSelectbox [data-baseweb="select"] > div:focus-within,
.stMultiSelect [data-baseweb="select"] > div:focus-within {
    border-color: var(--blue-500) !important; box-shadow: var(--ring) !important;
}
[data-testid="stWidgetLabel"] p { font-size: var(--fs-xs); font-weight: 600; }

[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); overflow: hidden;
    box-shadow: var(--shadow-xs);
}
[data-testid="stTable"] th {
    background: var(--surface-alt); color: var(--text-muted);
    font-size: var(--fs-2xs); text-transform: uppercase; letter-spacing: .06em;
}
[data-testid="stTable"] td { font-size: var(--fs-sm); font-variant-numeric: tabular-nums; }
[data-testid="stTable"] tr:hover td { background: var(--blue-50); }

.stTabs [data-baseweb="tab-list"] { gap: 2px; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] {
    height: 38px; padding: 0 14px; color: var(--text-muted); font-weight: 600; font-size: var(--fs-sm);
    border-radius: var(--radius-sm) var(--radius-sm) 0 0;
    transition: background-color var(--ease), color var(--ease);
}
.stTabs [data-baseweb="tab"] p { color: inherit; }
.stTabs [data-baseweb="tab"]:hover { background: var(--blue-50); color: var(--blue-600); }
.stTabs [data-baseweb="tab"]:focus-visible { outline: 2px solid var(--blue-500); outline-offset: -2px; }
.stTabs [aria-selected="true"] { color: var(--blue-600) !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--blue-500) !important; height: 3px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

[data-testid="stExpander"] {
    background: var(--surface); border: 1px solid var(--border) !important;
    border-radius: var(--radius-md); overflow: hidden;
    box-shadow: var(--shadow-xs);
}
[data-testid="stAlert"] {
    border-radius: var(--radius-md); padding: var(--space-2) var(--space-3);
    box-shadow: var(--shadow-xs);
}


/* =====================================================
   FOOTER
===================================================== */
.gfi-footer {
    margin-top: var(--space-3); padding-top: var(--space-3);
    border-top: 1px solid var(--border);
    font-size: var(--fs-2xs); color: var(--text-muted); text-align: center; line-height: 1.5;
}


/* =====================================================
   RESPONSIVE DESIGN
===================================================== */
@media (max-width: 1100px) {
    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        padding: 1.5rem 1.1rem 1rem 1.1rem !important;
    }
}

@media (max-width: 640px) {
    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        padding: 1rem .65rem .85rem .65rem !important;
    }

    h1 { font-size: var(--fs-xl) !important; }
    h2 { font-size: var(--fs-lg) !important; }
    h3 { font-size: 1rem !important; }

    .gfi-header { padding: .55rem .65rem; gap: .4rem; }
    .gfi-header .mark { width: 32px; height: 32px; font-size: var(--fs-xs); }
    .gfi-header .title { font-size: 1rem; }
    .gfi-header .subtitle { display: none; }
    .gfi-header .clock { padding-left: var(--space-2); }
    .gfi-header .clock .date { font-size: var(--fs-2xs); }
    .gfi-header .clock .time { font-size: var(--fs-sm); }

    .gfi-section .hint { display: none; }

    [data-testid="stMetricValue"] { font-size: 1.05rem !important; }
}


/* =====================================================
   REDUCED MOTION
===================================================== */
@media (prefers-reduced-motion: reduce) {
    .stApp *, .stApp *::before, .stApp *::after {
        transition: none !important;
        scroll-behavior: auto !important;
    }
    [data-testid="stMetric"]:hover { transform: none; }
}
</style>
"""


def apply_custom_styles() -> None:
    """Inject the global GFI theme. Call once per run, right after set_page_config."""
    st.markdown(_CSS, unsafe_allow_html=True)
