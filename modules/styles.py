"""
GFI global theme  ->  modules/styles.py

Compact, institutional-grade theme for the whole Streamlit app.
All colours, radii and spacing are CSS variables defined once in :root.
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

    --blue-600: #1D4ED8;
    --blue-500: #2563EB;
    --blue-400: #60A5FA;
    --blue-50:  #EFF6FF;

    --bg:            #F3F6FB;
    --surface:       #FFFFFF;
    --surface-alt:   #F8FAFC;
    --border:        #E2E8F0;
    --border-strong: #CBD5E1;

    --text-strong: #0F172A;
    --text:        #334155;
    --text-muted:  #64748B;

    --up:      #059669;
    --up-bg:   #ECFDF5;
    --down:    #DC2626;
    --down-bg: #FEF2F2;

    --radius-sm: 6px;
    --radius-md: 10px;
    --shadow-xs: 0 1px 2px rgba(15, 23, 42, .05);
    --shadow-sm: 0 1px 3px rgba(15, 23, 42, .07);
    --shadow-md: 0 6px 16px -6px rgba(15, 23, 42, .16);
    --ring:      0 0 0 3px rgba(37, 99, 235, .18);

    --gap: .7rem;
    --font: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
}


/* =====================================================
   GLOBAL / TOP-SPACING FIXES
===================================================== */
html, body, .stApp {
    font-family: var(--font);
    -webkit-font-smoothing: antialiased;
}

.stApp { background: var(--bg); color: var(--text); }

/* Streamlit's default top padding is ~6rem: this is the main cause of the gap */
.main .block-container,
[data-testid="stMainBlockContainer"] {
    padding: 2.6rem 1.75rem 1.25rem 1.75rem !important;
    max-width: 1680px;
}

/* Keep the header (sidebar toggle / toolbar) but make it slim and transparent */
header[data-testid="stHeader"] {
    background: transparent;
    height: 2.5rem;
    min-height: 0;
}

#MainMenu, footer { visibility: hidden; }

/* Tighter vertical rhythm between all elements */
[data-testid="stVerticalBlock"] { gap: var(--gap); }

hr { border: none !important; border-top: 1px solid var(--border) !important; margin: .75rem 0 !important; }

::selection { background: #DBEAFE; color: var(--navy-900); }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 8px; }
::-webkit-scrollbar-thumb:hover { background: #94A3B8; }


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
h1 { font-size: 1.6rem !important;  font-weight: 800 !important; }
h2 { font-size: 1.3rem !important;  font-weight: 700 !important; }
h3 { font-size: 1.05rem !important; font-weight: 650 !important; }
h4 { font-size: .95rem !important;  font-weight: 650 !important; }

/* Hide the "link" anchor icons Streamlit injects next to headings */
h1 a, h2 a, h3 a, h4 a,
[data-testid="stHeaderActionElements"] { display: none !important; }

p, li, label { color: var(--text); line-height: 1.55; }
[data-testid="stCaptionContainer"], small { color: var(--text-muted) !important; }
a { color: var(--blue-500); text-decoration: none; }
a:hover { color: var(--blue-600); text-decoration: underline; }


/* =====================================================
   SIDEBAR
===================================================== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--navy-900) 0%, var(--navy-950) 100%);
    border-right: 1px solid rgba(255, 255, 255, .06);
}
[data-testid="stSidebar"] > div:first-child { padding-top: .5rem; }
[data-testid="stSidebar"] * { color: #D6E0EE !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #FFFFFF !important; }
[data-testid="stSidebar"] hr { border-top: 1px solid rgba(255, 255, 255, .10) !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #8EA3BF !important; }

.gfi-side-brand {
    display: flex; align-items: center; gap: .6rem;
    padding: .25rem .25rem .75rem .25rem;
    margin-bottom: .5rem;
    border-bottom: 1px solid rgba(255, 255, 255, .10);
}
.gfi-side-brand .mark {
    width: 32px; height: 32px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--blue-500), var(--blue-400));
    color: #FFFFFF !important; font-weight: 800; font-size: .8rem; letter-spacing: .02em;
}
.gfi-side-brand .name { font-weight: 800; font-size: 1rem; color: #FFFFFF !important; line-height: 1.1; }
.gfi-side-brand .tag  { font-size: .68rem; color: #8EA3BF !important; letter-spacing: .04em; }

/* Navigation as a menu (no radio dots) */
[data-testid="stSidebar"] [role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%;
    padding: 7px 12px;
    border-radius: var(--radius-sm);
    border-left: 3px solid transparent;
    cursor: pointer;
    transition: background-color .15s ease, border-color .15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255, 255, 255, .07); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: rgba(37, 99, 235, .24);
    border-left-color: var(--blue-400);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
    color: #FFFFFF !important; font-weight: 600;
}
[data-testid="stSidebar"] [role="radiogroup"] label p { font-size: .88rem; margin: 0; }


/* =====================================================
   GFI HEADER BAR
===================================================== */
.gfi-header {
    display: flex; align-items: center; justify-content: space-between; gap: 1rem;
    padding: .65rem 1rem;
    background: linear-gradient(100deg, var(--navy-900) 0%, var(--navy-700) 100%);
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-sm);
}
.gfi-header .brand { display: flex; align-items: center; gap: .7rem; min-width: 0; }
.gfi-header .mark {
    flex: 0 0 auto;
    width: 34px; height: 34px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--blue-500), var(--blue-400));
    color: #FFFFFF; font-weight: 800; font-size: .85rem; letter-spacing: .02em;
}
.gfi-header .title { margin: 0; font-size: 1.15rem; font-weight: 800; color: #FFFFFF; letter-spacing: -.01em; line-height: 1.15; }
.gfi-header .subtitle { margin: 0; font-size: .72rem; color: #9FB3CF; letter-spacing: .08em; text-transform: uppercase; }
.gfi-header .clock { text-align: right; flex: 0 0 auto; }
.gfi-header .clock .date { font-size: .78rem; color: #C5D3E5; line-height: 1.2; }
.gfi-header .clock .time {
    font-size: 1.05rem; font-weight: 700; color: #FFFFFF;
    font-variant-numeric: tabular-nums; line-height: 1.2;
}
.gfi-header .clock .tz { font-size: .68rem; color: #9FB3CF; font-weight: 600; margin-left: 4px; }


/* =====================================================
   SECTION HEADINGS
===================================================== */
.gfi-section {
    display: flex; align-items: baseline; justify-content: space-between; gap: .75rem;
    margin: .35rem 0 0 0;
    padding-bottom: .4rem;
    border-bottom: 1px solid var(--border);
}
.gfi-section .label {
    font-size: .8rem; font-weight: 700; color: var(--navy-800);
    text-transform: uppercase; letter-spacing: .08em;
    display: flex; align-items: center; gap: .5rem;
}
.gfi-section .label::before {
    content: ""; width: 3px; height: .95em; border-radius: 2px; background: var(--blue-500);
}
.gfi-section .hint { font-size: .72rem; color: var(--text-muted); text-align: right; }


/* =====================================================
   MARKET CARDS  (st.metric)
===================================================== */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: .6rem .8rem;
    box-shadow: var(--shadow-xs);
    transition: box-shadow .15s ease, border-color .15s ease;
}
[data-testid="stMetric"]:hover { box-shadow: var(--shadow-md); border-color: var(--border-strong); }

[data-testid="stMetricLabel"] { margin-bottom: 0; }
[data-testid="stMetricLabel"] p, [data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
    font-size: .68rem !important; font-weight: 700 !important;
    text-transform: uppercase; letter-spacing: .06em;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
[data-testid="stMetricValue"] {
    color: var(--text-strong) !important;
    font-size: 1.2rem !important; font-weight: 750 !important;
    letter-spacing: -.02em; line-height: 1.25;
    font-variant-numeric: tabular-nums;
}
[data-testid="stMetricDelta"] {
    font-size: .76rem !important; font-weight: 650 !important;
    font-variant-numeric: tabular-nums;
}

/* Responsive grid: any row of metric cards wraps into equal-width cards
   (7 across on desktop, 3-4 on tablets, 2 on phones). */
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
    padding: .6rem .8rem;
    margin: 0 0 .5rem 0;
    box-shadow: var(--shadow-xs);
    transition: border-color .15s ease, box-shadow .15s ease;
    overflow: hidden;
}
.news-card:hover { border-left-color: var(--blue-600); box-shadow: var(--shadow-sm); }

.news-card a, .news-card .headline {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
    overflow-wrap: anywhere;
    word-break: break-word;
    color: var(--text-strong) !important;
    font-size: .88rem; font-weight: 650; line-height: 1.4;
    text-decoration: none;
}
.news-card a:hover { color: var(--blue-500) !important; text-decoration: none; }

.news-card .nc-meta, .small-text {
    margin-top: .3rem;
    color: var(--text-muted) !important;
    font-size: .7rem; font-weight: 500;
}

/* The news pair: side by side on desktop, stacked on tablets and phones */
[data-testid="stHorizontalBlock"]:has(.gfi-news-row) { align-items: flex-start; }
@media (max-width: 900px) {
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) { flex-wrap: wrap !important; }
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.gfi-news-row) > [data-testid="column"] {
        flex: 1 1 100% !important; width: 100% !important; min-width: 100% !important;
    }
}

/* Scrollable news panels (st.container(height=...)) */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: var(--radius-md);
    border-color: var(--border);
    background: var(--surface-alt);
}


/* =====================================================
   COMMON WIDGETS
===================================================== */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    background: var(--surface); color: var(--text-strong) !important;
    border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    padding: .38rem .95rem; font-weight: 600; font-size: .85rem;
    box-shadow: var(--shadow-xs); transition: all .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
    border-color: var(--blue-500); color: var(--blue-600) !important; background: var(--blue-50);
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(180deg, #2F6CF0 0%, var(--blue-600) 100%);
    color: #FFFFFF !important; border: 1px solid var(--blue-600);
}
.stButton > button:focus-visible { outline: none; box-shadow: var(--ring); }

.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea,
.stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
    background: var(--surface) !important; color: var(--text-strong) !important;
    border: 1px solid var(--border-strong) !important; border-radius: var(--radius-sm) !important;
}
.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
    border-color: var(--blue-500) !important; box-shadow: var(--ring) !important;
}
[data-testid="stWidgetLabel"] p { font-size: .78rem; font-weight: 600; }

[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); overflow: hidden;
}

.stTabs [data-baseweb="tab-list"] { gap: 2px; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { height: 38px; padding: 0 14px; color: var(--text-muted); font-weight: 600; font-size: .85rem; }
.stTabs [aria-selected="true"] { color: var(--blue-600) !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--blue-500) !important; height: 3px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

[data-testid="stExpander"] {
    background: var(--surface); border: 1px solid var(--border) !important;
    border-radius: var(--radius-md); overflow: hidden;
}
[data-testid="stAlert"] { border-radius: var(--radius-md); padding: .5rem .75rem; }


/* =====================================================
   FOOTER
===================================================== */
.gfi-footer {
    margin-top: .75rem; padding-top: .6rem;
    border-top: 1px solid var(--border);
    font-size: .7rem; color: var(--text-muted); text-align: center; line-height: 1.5;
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

    h1 {
        font-size: 1.3rem !important;
    }

    h2 {
        font-size: 1.15rem !important;
    }

    h3 {
        font-size: 1rem !important;
    }

    .gfi-header {
        padding: .55rem .65rem;
        gap: .4rem;
    }

    .gfi-header .title {
        font-size: 1rem;
    }

    .gfi-header .subtitle {
        display: none;
    }

    .gfi-header .clock .date {
        font-size: .65rem;
    }

    .gfi-header .clock .time {
        font-size: .85rem;
    }

    .gfi-section .hint {
        display: none;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.05rem !important;
    }

}
```
</style>
"""


def apply_custom_styles() -> None:
    """Inject the global GFI theme. Call once per run, right after set_page_config."""
    st.markdown(_CSS, unsafe_allow_html=True)
