"""
gold_style.py  -  one place for the look of the app.
Put this file in the same folder as app.py.
"""
from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

# A subtle diamond pattern drawn in SVG (no image download needed)
_PATTERN = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80'%3E"
    "%3Cpath d='M40 14l12 14-12 14-12-14z' fill='none' stroke='%23D8B76A' stroke-opacity='.16' stroke-width='1.5'/%3E"
    "%3Ccircle cx='0' cy='0' r='3' fill='%23D8B76A' fill-opacity='.18'/%3E"
    "%3Ccircle cx='80' cy='80' r='3' fill='%23D8B76A' fill-opacity='.18'/%3E%3C/svg%3E"
)

_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Poppins:wght@400;500;600;700&display=swap');
:root {{
    --burgundy: #70232F;
    --champagne: #D8B76A;
    --ivory: #FAF6EF;
    --brown: #3D2024;
    --cream: #FFFDF8;
}}

/* ---------- Page background ---------- */
#MainMenu, footer {{visibility: hidden;}}
.stApp {{
    background:
        url("{_PATTERN}"),
        radial-gradient(circle at 8% 5%, rgba(216,183,106,.18), transparent 34%),
        radial-gradient(circle at 96% 18%, rgba(112,35,47,.07), transparent 34%),
        linear-gradient(180deg, var(--ivory) 0%, #F7F0E4 100%);
    background-attachment: fixed;
    color: var(--brown);
}}
html, body, [class*="css"], .stApp {{font-family: 'Poppins', sans-serif;}}

/* ---------- Main showroom card ---------- */
.block-container {{
    max-width: 1440px;
    background: rgba(255,253,248,.96);
    border: 1px solid rgba(216,183,106,.72);
    border-radius: 28px;
    padding: clamp(1.4rem, 3vw, 2.6rem) !important;
    margin: 1.25rem auto 2rem;
    box-shadow: 0 20px 55px rgba(61,32,36,.12);
}}

/* ---------- Typography and section headings ---------- */
html {{font-size: 16px;}}
body, p, label, [data-testid="stMarkdownContainer"] {{color: var(--brown);}}
h1, h2, h3 {{
    font-family: 'Playfair Display', Georgia, serif !important;
    color: var(--burgundy) !important;
}}
h3 {{
    padding-bottom: .45rem;
    border-bottom: 1px solid rgba(216,183,106,.55);
}}
[data-testid="stWidgetLabel"] p {{
    font-size: 1rem !important;
    font-weight: 600 !important;
    color: var(--brown) !important;
}}
input, textarea {{
    font-size: 1rem !important;
    font-weight: 500 !important;
    color: var(--brown) !important;
}}
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="select"] > div {{
    background: var(--cream);
    border: 1px solid rgba(112,35,47,.18);
    border-radius: 12px;
    transition: border-color .18s ease, box-shadow .18s ease;
}}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="textarea"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {{
    border-color: var(--champagne);
    box-shadow: 0 0 0 3px rgba(216,183,106,.2);
}}
div[data-baseweb="select"] > div {{
    font-size: 1rem !important;
    min-height: 2.8rem;
}}
[data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p {{
    font-size: 1rem !important;
    font-weight: 500 !important;
    color: var(--brown) !important;
}}
input[type="radio"], input[type="checkbox"] {{
    accent-color: var(--burgundy);
}}
div[data-testid="stExpander"] {{
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.65);
    border-radius: 16px;
    box-shadow: 0 7px 20px rgba(61,32,36,.06);
    overflow: hidden;
}}
div[data-testid="stAlert"] {{
    border-radius: 14px;
}}

/* ---------- Header banner ---------- */
.hero {{
    position: relative;
    display: grid;
    grid-template-columns: minmax(0, 1.05fr) minmax(300px, .95fr);
    align-items: center;
    gap: clamp(1.2rem, 3vw, 2.8rem);
    padding: clamp(1.5rem, 3vw, 2.6rem);
    border-radius: 22px;
    margin-bottom: 22px;
    overflow: hidden;
    background:
        radial-gradient(circle at 78% 50%, rgba(216,183,106,.13), transparent 34%),
        linear-gradient(125deg, #511821 0%, #70232F 55%, #812D39 100%);
    border: 1px solid var(--champagne);
    box-shadow: 0 16px 36px rgba(61,32,36,.22), inset 0 0 0 5px rgba(216,183,106,.07);
}}
.hero::before, .hero::after {{
    content: "✧";
    position: absolute;
    color: rgba(216,183,106,.34);
    font-family: Georgia, serif;
    pointer-events: none;
}}
.hero::before {{top: 12px; left: 18px; font-size: 1.4rem;}}
.hero::after {{right: 18px; bottom: 8px; font-size: 1.8rem;}}
.hero-copy {{
    position: relative;
    z-index: 1;
    text-align: left;
}}
.hero-eyebrow {{
    color: #E8D19B;
    font-size: .73rem;
    font-weight: 600;
    letter-spacing: .22em;
    text-transform: uppercase;
}}
.hero-eyebrow span {{color: var(--champagne); padding: 0 .45rem;}}
.hero-rule {{
    display: flex;
    align-items: center;
    gap: 10px;
    width: min(230px, 75%);
    margin: 14px 0;
    color: var(--champagne);
}}
.hero-rule span {{height: 1px; flex: 1; background: linear-gradient(90deg, transparent, var(--champagne));}}
.hero-rule span:last-child {{background: linear-gradient(90deg, var(--champagne), transparent);}}
.hero-rule i {{font-size: .72rem; font-style: normal;}}
.hero-note {{
    margin-top: 18px;
    color: #E8D19B;
    font-size: .78rem;
    letter-spacing: .08em;
}}
.hero h1 {{
    font-family: 'Playfair Display', Georgia, serif;
    font-weight: 700;
    font-size: clamp(1.8rem, 3.2vw, 2.75rem);
    line-height: 1.12;
    margin: 10px 0 0;
    color: var(--champagne) !important;
}}
.hero-copy > p {{color: #F7EBD0; font-size: 1.02rem; margin: 0; letter-spacing: .04em;}}
.hero-gallery {{
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 1.05fr .95fr;
    align-items: center;
    gap: 12px;
    min-width: 0;
}}
.hero-photo {{
    min-width: 0;
    height: clamp(190px, 24vw, 310px);
    margin: 0;
    overflow: hidden;
    border: 1px solid rgba(216,183,106,.9);
    border-radius: 16px;
    background: #3D2024;
    box-shadow: 0 12px 26px rgba(25,8,11,.3);
}}
.hero-photo-secondary {{height: clamp(160px, 20vw, 255px); margin-top: 34px;}}
.hero-photo img {{display: block; width: 100%; height: 100%; object-fit: cover;}}

/* ---------- Product image gallery ---------- */
div[class*="st-key-design-selection-grid"] div[data-testid="stHorizontalBlock"] {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: .85rem;
}}
div[class*="st-key-design-selection-grid"] div[data-testid="stHorizontalBlock"] > div {{
    width: auto !important;
    min-width: 0 !important;
    flex: initial !important;
}}
div[class*="st-key-design-card-"] {{
    height: 100%;
    padding: .5rem;
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.62);
    border-radius: 15px;
    box-shadow: 0 7px 18px rgba(61,32,36,.07);
    transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
}}
div[class*="st-key-design-card-"][class*="-selected"] {{
    border: 2px solid var(--champagne);
    box-shadow: 0 10px 24px rgba(112,35,47,.16);
    transform: translateY(-2px);
}}
div[class*="st-key-design-card-"] [data-testid="stImage"] img {{
    display: block;
    width: 100%;
    aspect-ratio: 3 / 2;
    object-fit: cover;
    border-radius: 10px;
}}
div[class*="st-key-design-card-"] [data-testid="stCaptionContainer"] p {{
    min-height: 2.7em;
    margin: .45rem 0 .1rem;
    color: var(--burgundy);
    font-family: 'Playfair Display', Georgia, serif;
    font-size: .98rem !important;
    font-weight: 700 !important;
    text-align: center !important;
}}
div[class*="st-key-jewel-gallery-grid"] div[data-testid="stHorizontalBlock"] {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: .85rem;
}}
div[class*="st-key-jewel-gallery-grid"] div[data-testid="stHorizontalBlock"] > div {{
    width: auto !important;
    min-width: 0 !important;
    flex: initial !important;
}}
div[class*="st-key-jewel-gallery-"] {{
    height: 100%;
    padding: .55rem;
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.62);
    border-radius: 16px;
    box-shadow: 0 7px 18px rgba(61,32,36,.07);
    transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
}}
div[class*="st-key-jewel-gallery-"][class*="-selected"] {{
    border: 2px solid var(--champagne);
    box-shadow: 0 10px 24px rgba(112,35,47,.16);
    transform: translateY(-2px);
}}
div[class*="st-key-jewel-gallery-"] [data-testid="stImage"] img {{
    display: block;
    width: 100%;
    aspect-ratio: 3 / 2;
    object-fit: cover;
    border-radius: 11px;
}}
div[class*="st-key-jewel-gallery-"] [data-testid="stCaptionContainer"] p {{
    margin: .55rem 0 .1rem;
    color: var(--burgundy);
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    text-align: center !important;
}}
.gallery-selected {{
    margin-top: .35rem;
    color: #80652D;
    font-size: .68rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-align: center;
    text-transform: uppercase;
}}

/* ---------- Result boxes ---------- */
.amt {{
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.8);
    border-radius: 16px;
    padding: 12px 16px;
    box-shadow: 0 7px 18px rgba(61,32,36,.07);
    margin-top: 4px;
}}
.amt .name {{
    font-size: .78rem;
    font-weight: 700;
    color: var(--burgundy);
    text-transform: uppercase;
    letter-spacing: .8px;
}}
.amt .val {{font-size: 1.75rem; font-weight: 700; color: var(--brown);}}
.amt.total {{
    background: linear-gradient(135deg, #5C1C27, var(--burgundy));
    border: 1px solid var(--champagne);
    box-shadow: 0 10px 24px rgba(61,32,36,.2);
}}
.amt.total .name {{color: #F1DDAA;}}
.amt.total .val {{color: var(--cream); font-size: 2rem;}}
.summary-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: .8rem;
    margin: .75rem 0 1rem;
}}
.summary-card {{
    min-width: 0;
    padding: 1rem 1.05rem;
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.78);
    border-radius: 15px;
    box-shadow: 0 7px 18px rgba(61,32,36,.07);
}}
.summary-card-emphasis {{
    border-color: var(--champagne);
    background: linear-gradient(145deg, #FFFDF8, #FCF7EA);
    box-shadow: 0 9px 22px rgba(61,32,36,.11);
}}
.summary-card-label {{
    display: block;
    color: var(--burgundy);
    font-size: .75rem;
    font-weight: 700;
    letter-spacing: .055em;
    text-transform: uppercase;
}}
.summary-card-note {{
    display: block;
    margin-top: .18rem;
    color: #80652D;
    font-size: .68rem;
}}
.summary-card-value {{
    display: block;
    margin-top: .45rem;
    color: var(--brown);
    font-size: clamp(1.05rem, 1.55vw, 1.5rem);
    font-weight: 700;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}}
.summary-card-emphasis .summary-card-value {{color: var(--burgundy);}}

/* ---------- Items in the bill ---------- */
div[class*="st-key-bill-item-card-"] {{
    height: 100%;
    margin-bottom: .75rem;
    padding: .7rem;
    background: var(--cream);
    border: 1px solid rgba(216,183,106,.72);
    border-radius: 17px;
    box-shadow: 0 8px 20px rgba(61,32,36,.08);
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {{
    flex-wrap: nowrap !important;
    align-items: flex-start;
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:first-child {{
    flex: 0 0 120px !important;
    width: 120px !important;
    min-width: 0 !important;
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:last-child {{
    flex: 1 1 0% !important;
    width: 0 !important;
    min-width: 0 !important;
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:last-child [data-testid="stHorizontalBlock"] {{
    flex-wrap: nowrap !important;
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:last-child [data-testid="stHorizontalBlock"] > div:first-child {{
    flex: 1 1 0% !important;
    min-width: 0 !important;
}}
div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:last-child [data-testid="stHorizontalBlock"] > div:last-child {{
    flex: 0 0 44px !important;
    width: 44px !important;
    min-width: 0 !important;
}}
div[class*="st-key-bill-item-card-"] [data-testid="stImage"] img {{
    display: block;
    width: 100%;
    max-width: 120px !important;
    aspect-ratio: 1 / 1;
    object-fit: cover;
    border: 1px solid rgba(216,183,106,.8);
    border-radius: 13px;
}}
.bill-item-title {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: .55rem;
    margin: .1rem 0 .25rem;
    color: var(--burgundy);
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.2rem;
    font-weight: 700;
}}
.bill-item-purity {{
    padding: .2rem .55rem;
    color: #80652D;
    background: rgba(216,183,106,.16);
    border: 1px solid rgba(216,183,106,.68);
    border-radius: 999px;
    font-family: 'Poppins', sans-serif;
    font-size: .72rem;
    letter-spacing: .04em;
}}
.bill-item-description {{
    color: #72585A;
    font-size: .76rem;
    overflow-wrap: anywhere;
}}
.bill-item-details {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: .55rem;
    margin-top: .65rem;
}}
.bill-item-metric {{
    min-width: 0;
    padding: .55rem .65rem;
    background: rgba(250,246,239,.86);
    border: 1px solid rgba(216,183,106,.4);
    border-radius: 10px;
}}
.bill-item-metric span {{
    display: block;
    margin-bottom: .18rem;
    color: #80652D;
    font-size: .64rem;
    font-weight: 700;
    letter-spacing: .06em;
    text-transform: uppercase;
}}
.bill-item-metric strong {{
    display: block;
    color: var(--brown);
    font-size: .9rem;
    font-weight: 600;
    overflow-wrap: anywhere;
}}
.bill-item-metric.total {{
    background: linear-gradient(135deg, #5C1C27, var(--burgundy));
    border-color: var(--champagne);
}}
.bill-item-metric.total span {{color: #F1DDAA;}}
.bill-item-metric.total strong {{color: var(--cream); font-size: 1rem;}}

/* ---------- Buttons ---------- */
.stButton > button, .stDownloadButton > button {{
    font-size: 1rem;
    font-weight: 600;
    padding: .65rem 1.35rem;
    min-height: 2.8rem;
    border: 1px solid var(--champagne);
    border-radius: 12px;
    color: var(--cream);
    background: linear-gradient(135deg, #5C1C27, var(--burgundy));
    box-shadow: 0 6px 15px rgba(61,32,36,.16);
    transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
    color: var(--cream);
    filter: brightness(1.12);
    transform: translateY(-1px);
    box-shadow: 0 9px 20px rgba(61,32,36,.22);
}}
.stButton > button:focus, .stDownloadButton > button:focus {{
    color: var(--cream);
    border-color: var(--champagne);
    box-shadow: 0 0 0 3px rgba(216,183,106,.3);
}}
.st-key-totalbar {{position: sticky; top: 1rem; z-index: 999;}}
.totalbar {{
    display: flex;
    justify-content: space-around;
    gap: 10px;
    flex-wrap: wrap;
    padding: 12px 16px;
    border: 1px solid var(--champagne);
    border-radius: 16px;
    font-size: .95rem;
    color: var(--cream);
    background: linear-gradient(135deg, #5C1C27, var(--burgundy));
    box-shadow: 0 8px 20px rgba(61,32,36,.2);
}}
.totalbar b {{font-size: 1.35rem; color: #F1DDAA;}}

@media (max-width: 768px) {{
    .block-container {{
        padding: 1.2rem .9rem 2rem !important;
        margin: .55rem auto 1rem;
        border-radius: 20px;
    }}
    div[class*="st-key-design-card-"] {{padding: .4rem; border-radius: 13px;}}
    div[class*="st-key-design-card-"] [data-testid="stCaptionContainer"] p {{font-size: .9rem !important;}}
    @media (max-width: 600px) {{
        div[class*="st-key-design-selection-grid"] div[data-testid="stHorizontalBlock"] {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
        div[class*="st-key-jewel-gallery-grid"] div[data-testid="stHorizontalBlock"] {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    .hero {{
        grid-template-columns: 1fr;
        gap: 1.2rem;
        padding: 1.5rem 1.2rem;
        border-radius: 18px;
    }}
    .hero-copy {{text-align: center;}}
    .hero-rule {{margin: 12px auto;}}
    .hero-note {{margin-top: 12px;}}
    .hero-gallery {{width: min(100%, 560px); margin: 0 auto;}}
    .hero-photo {{height: clamp(170px, 42vw, 240px);}}
    .hero-photo-secondary {{height: clamp(150px, 36vw, 210px); margin-top: 20px;}}
    div[class*="st-key-jewel-gallery-"] {{padding: .4rem; border-radius: 13px;}}
    div[class*="st-key-jewel-gallery-"] [data-testid="stCaptionContainer"] p {{font-size: .95rem !important;}}
    .amt {{padding: 10px 12px;}}
    .amt .val {{font-size: 1.4rem;}}
    .amt.total .val {{font-size: 1.6rem;}}
    .summary-grid {{grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem;}}
    .summary-card {{padding: .8rem .85rem;}}
    .totalbar {{justify-content: space-between; padding: 10px 12px;}}
    .totalbar b {{font-size: 1.1rem;}}
}}
@media (max-width: 480px) {{
    .block-container {{padding: 1rem .75rem 1.5rem !important;}}
    .hero {{padding: 1.35rem .9rem 1rem;}}
    .hero-eyebrow {{font-size: .63rem; letter-spacing: .16em;}}
    .hero-copy > p {{font-size: .91rem;}}
    .hero-note {{font-size: .68rem;}}
    .hero-gallery {{gap: 8px;}}
    .hero-photo {{height: 155px; border-radius: 12px;}}
    .hero-photo-secondary {{height: 140px; margin-top: 14px;}}
    .summary-grid {{gap: .5rem;}}
    .summary-card {{padding: .7rem .65rem; border-radius: 12px;}}
    .summary-card-label {{font-size: .63rem; letter-spacing: .03em;}}
    .summary-card-note {{font-size: .6rem;}}
    .summary-card-value {{font-size: clamp(.95rem, 4vw, 1.2rem);}}
    .totalbar {{flex-direction: column; align-items: stretch; gap: 4px;}}
    .totalbar span {{display: flex; justify-content: space-between; align-items: center;}}
    div[class*="st-key-bill-item-card-"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > div:first-child {{
        flex-basis: 76px !important;
        width: 76px !important;
    }}
    div[class*="st-key-bill-item-card-"] [data-testid="stImage"] img {{
        max-width: 76px !important;
    }}
    .bill-item-details {{grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .4rem;}}
    .bill-item-metric {{padding: .45rem .5rem;}}
    .bill-item-metric span {{font-size: .6rem;}}
    .bill-item-metric strong {{font-size: .82rem;}}
    .stButton > button, .stDownloadButton > button {{width: 100%;}}
}}
</style>
"""


def apply():
    """Call once, right after st.set_page_config(...)"""
    st.markdown(_CSS, unsafe_allow_html=True)


def header(
    title="Gold Jewellery Price Calculator",
    subtitle="Rings • Chains • Bangles • Necklaces",
    images=(
        ("images/bridal_gold_jewellery.jpg", "Indian bridal gold jewellery"),
        ("images/gold_necklace_detail.jpg", "Traditional gold necklace with gemstone details"),
    ),
):
    """Shows the luxury showroom banner using locally bundled photographs."""
    photo_cards = []
    for index, (relative_path, alt_text) in enumerate(images):
        image_path = Path(__file__).parent / relative_path
        image_data = b64encode(image_path.read_bytes()).decode("ascii")
        photo_cards.append(
            f'<figure class="hero-photo{" hero-photo-secondary" if index else ""}">'
            f'<img src="data:image/jpeg;base64,{image_data}" alt="{escape(alt_text)}"></figure>'
        )
    photos_html = "".join(photo_cards)
    st.markdown(
        f'<div class="hero">'
        f'<div class="hero-copy">'
        f'<div class="hero-eyebrow"><span>✧</span> THE ART OF INDIAN GOLD <span>✧</span></div>'
        f'<h1>{escape(title)}</h1>'
        f'<div class="hero-rule"><span></span><i>◆</i><span></span></div>'
        f'<p>{escape(subtitle)}</p>'
        f'<div class="hero-note">TIMELESS CRAFTSMANSHIP&nbsp; · &nbsp;HEIRLOOM BEAUTY</div>'
        f'</div><div class="hero-gallery">{photos_html}</div></div>',
        unsafe_allow_html=True,
    )


def section(icon, text):
    """A heading with an icon, e.g. section('👤', 'Customer details')"""
    st.subheader(f"{icon} {text}")
