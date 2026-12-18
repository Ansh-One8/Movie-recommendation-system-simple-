import os
import pickle
from pathlib import Path
from html import escape

import pandas as pd
import requests
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "movie_recommender.pkl"
TMDB_IMAGE = "https://image.tmdb.org/t/p"
TMDB_API = "https://api.themoviedb.org/3"

st.set_page_config(
    page_title="GILDED — Cinema",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

def get_api_key():
    try:
        return st.secrets.get("TMDB_API_KEY", "") or os.getenv("TMDB_API_KEY", "")
    except Exception:
        return os.getenv("TMDB_API_KEY", "")

TMDB_KEY = get_api_key()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root {
  --bg:#090a0c; --panel:#121418; --panel2:#191c21; --ink:#f4f1e9;
  --muted:#a4a5a7; --gold:#d4ad62; --gold2:#9b7436; --line:rgba(212,173,98,.22);
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:var(--bg); color:var(--ink);}
header, footer, #MainMenu {visibility:hidden;}
.block-container {max-width:1480px; padding:1.2rem 3.2rem 4rem;}
[data-testid="stSidebar"] {background:#0e1013;border-right:1px solid var(--line);}
.brand {display:flex;align-items:center;gap:12px;letter-spacing:.28em;font-size:.78rem;font-weight:700;color:#f4f1e9;margin:0 0 2.2rem;}
.brand-icon {width:38px;height:38px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;color:var(--gold);background:#191710;font-size:1.2rem;}
.brand span {color:var(--gold);}
.topline {display:flex;justify-content:space-between;align-items:center;margin-bottom:2rem;color:#aaa;font-size:.76rem;letter-spacing:.17em;text-transform:uppercase;}
.topline b {color:var(--gold);font-weight:600;}
.hero {position:relative;min-height:520px;border-radius:22px;overflow:hidden;background:#17191d;margin-bottom:2.4rem;border:1px solid rgba(255,255,255,.08);}
.hero-bg {position:absolute;inset:0;background-size:cover;background-position:center 35%;filter:brightness(.67);}
.hero-shade {position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,6,8,.96) 0%,rgba(5,6,8,.76) 38%,rgba(5,6,8,.12) 100%),linear-gradient(0deg,rgba(5,6,8,.78),transparent 50%);}
.hero-content {position:relative;z-index:2;padding:4.5rem 4rem 3.5rem;max-width:650px;}
.kicker {color:var(--gold);font-size:.68rem;letter-spacing:.28em;text-transform:uppercase;font-weight:700;margin-bottom:1.1rem;}
.hero h1 {font-family:'Playfair Display',serif;font-size:clamp(3rem,6vw,5.7rem);line-height:.98;letter-spacing:-.035em;margin:0 0 1rem;color:#fff;}
.hero-meta {color:#eee;font-size:.88rem;letter-spacing:.06em;margin-bottom:1.1rem;}
.hero-copy {color:#d0d0cf;line-height:1.75;font-size:.96rem;max-width:540px;margin-bottom:1.8rem;}
.hero-note {color:var(--gold);font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;}
.section-head {display:flex;align-items:end;justify-content:space-between;margin:2.5rem 0 1rem;}
.section-kicker {color:var(--gold);font-size:.65rem;letter-spacing:.25em;font-weight:700;text-transform:uppercase;margin-bottom:.4rem;}
.section-title {font-family:'Playfair Display',serif;color:#f4f1e9;font-size:2rem;margin:0;}
.section-sub {color:#8e9094;font-size:.82rem;margin-top:.4rem;}
.movie-card {background:var(--panel);border:1px solid rgba(255,255,255,.07);border-radius:13px;overflow:hidden;transition:transform .2s,border-color .2s;height:100%;}
.movie-card:hover {transform:translateY(-5px);border-color:var(--gold);}
.poster {width:100%;aspect-ratio:2/3;object-fit:cover;display:block;background:linear-gradient(145deg,#29251d,#111318);}
.poster-fallback {width:100%;aspect-ratio:2/3;display:flex;align-items:center;justify-content:center;text-align:center;padding:16px;background:linear-gradient(145deg,#39301e,#14161b);color:#d8b76f;font-family:'Playfair Display',serif;font-size:1.25rem;}
.card-body {padding:13px 13px 16px;}
.rank {font-size:.59rem;color:var(--gold);letter-spacing:.18em;font-weight:700;text-transform:uppercase;margin-bottom:7px;}
.card-title {font-family:'Playfair Display',serif;font-size:1.05rem;color:#f4f1e9;line-height:1.25;min-height:2.6rem;}
.card-meta {font-size:.7rem;color:#9b9da1;margin-top:7px;}
.card-meta strong {color:var(--gold);font-weight:600;}
.pill {display:inline-block;border:1px solid var(--line);color:#c8ae7c;border-radius:99px;padding:3px 8px;font-size:.6rem;margin:8px 4px 0 0;}
.search-panel {background:var(--panel);border:1px solid var(--line);border-radius:15px;padding:1.1rem 1.2rem;margin:1.4rem 0 2.2rem;}
div[data-baseweb="select"] > div {background:#191c21!important;border:1px solid #38342b!important;border-radius:9px!important;color:#fff!important;}
.stButton>button, .stFormSubmitButton>button {background:linear-gradient(135deg,#d7b56e,#a77e3c)!important;color:#101114!important;border:0!important;border-radius:8px!important;font-weight:700!important;min-height:44px;}
.stButton>button:hover,.stFormSubmitButton>button:hover {filter:brightness(1.1);}
div[data-testid="stAlert"] {background:#17191d;border:1px solid var(--line);color:#eee;}
.footer {border-top:1px solid var(--line);padding-top:1.2rem;margin-top:3rem;color:#686b70;font-size:.68rem;letter-spacing:.16em;}
div[data-testid="stMarkdownContainer"] p {color:inherit;}
@media(max-width:800px){.block-container{padding:1rem 1rem 3rem}.hero{min-height:480px}.hero-content{padding:3rem 1.5rem}.hero-shade{background:linear-gradient(90deg,rgba(5,6,8,.92),rgba(5,6,8,.42)),linear-gradient(0deg,rgba(5,6,8,.8),transparent)}.topline{font-size:.62rem}}
</style>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner="Loading your cinema universe…")
def load_model(path):
    with open(path, "rb") as f:
        return pickle.load(f)

@st.cache_data(ttl=60*60*24, show_spinner=False)
def tmdb_search(title, api_key):
    if not api_key:
        return {}
    try:
        response = requests.get(
            f"{TMDB_API}/search/movie",
            params={"api_key": api_key, "query": title},
            timeout=12,
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        return results[0] if results else {}
    except (requests.RequestException, ValueError, KeyError):
        return {}

def image_url(movie):
    path = movie.get("poster_path")
    if isinstance(path, str) and path.strip() and path.lower() != "nan":
        return f"{TMDB_IMAGE}/w500{path}"
    found = tmdb_search(str(movie.get("title", "")), TMDB_KEY)
    path = found.get("poster_path")
    return f"{TMDB_IMAGE}/w500{path}" if path else None

def backdrop_url(movie):
    found = tmdb_search(str(movie.get("title", "")), TMDB_KEY)
    path = found.get("backdrop_path") or found.get("poster_path")
    return f"{TMDB_IMAGE}/original{path}" if path else None

def clean(value, fallback=""):
    if value is None:
        return fallback
    try:
        if pd.isna(value):
            return fallback
    except (TypeError, ValueError):
        pass
    return str(value)

def render_card(movie, rank=None):
    title = clean(movie.get("title"), "Untitled")
    poster = image_url(movie)
    year = clean(movie.get("release_year"), "—")
    try:
        rating = float(movie.get("vote_average", 0))
        rating_text = f"★ {rating:.1f}" if rating > 0 else "Not rated"
    except (TypeError, ValueError):
        rating_text = "Not rated"
    poster_html = (
        f'<img class="poster" src="{escape(poster)}" alt="{escape(title)} poster" loading="lazy">'
        if poster else f'<div class="poster-fallback">✦<br>{escape(title)}</div>'
    )
    rank_html = f'<div class="rank">PICK {rank:02d}</div>' if rank else '<div class="rank">GILDED SELECTION</div>'
    st.markdown(
        f'<div class="movie-card">{poster_html}<div class="card-body">{rank_html}'
        f'<div class="card-title">{escape(title)}</div>'
        f'<div class="card-meta">{escape(year)} &nbsp;·&nbsp; <strong>{rating_text}</strong></div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="brand"><div class="brand-icon">✦</div> GILDED <span>/</span> CINEMA</div>',
    unsafe_allow_html=True
)
st.markdown('<div class="topline"><div>THE ART OF <b>WHAT TO WATCH</b></div><div>CURATED CINEMA &nbsp;·&nbsp; VOL. 01</div></div>', unsafe_allow_html=True)

if not MODEL_PATH.exists():
    st.error("Recommendation model not found. Run `python build_model.py` from this project folder first.")
    st.stop()

try:
    bundle = load_model(str(MODEL_PATH))
    movies = bundle["movies"].copy()
    similarity = bundle["similarity"]
except Exception as exc:
    st.error(f"Could not load movie_recommender.pkl: {exc}")
    st.stop()

if movies.empty or "title" not in movies.columns:
    st.error("The saved model does not contain a valid movie catalogue. Rebuild it with build_model.py.")
    st.stop()

movies["title"] = movies["title"].fillna("Untitled").astype(str)
titles = movies["title"].tolist()
default_title = "Spectre" if "Spectre" in titles else titles[0]
default_idx = titles.index(default_title)
featured = movies.iloc[default_idx].to_dict()
featured_backdrop = backdrop_url(featured)
background_style = f'background-image:url("{featured_backdrop}");' if featured_backdrop else ''

overview = clean(featured.get("overview"), "Explore a handpicked world of stories, genres and unforgettable characters.")
if len(overview) > 260:
    overview = overview[:257].rsplit(" ", 1)[0] + "…"
year = clean(featured.get("release_year"), "—")
try:
    rating = float(featured.get("vote_average", 0))
    rating_label = f"★ {rating:.1f}" if rating > 0 else "★ —"
except (TypeError, ValueError):
    rating_label = "★ —"

st.markdown(
    f'<section class="hero"><div class="hero-bg" style="{background_style}"></div>'
    f'<div class="hero-shade"></div><div class="hero-content">'
    f'<div class="kicker">TONIGHT’S FEATURED FILM</div>'
    f'<h1>{escape(default_title)}</h1>'
    f'<div class="hero-meta">{escape(year)} &nbsp; · &nbsp; {rating_label} &nbsp; · &nbsp; TMDB COLLECTION</div>'
    f'<div class="hero-copy">{escape(overview)}</div>'
    f'<div class="hero-note">✦ &nbsp; A story worth staying in for</div>'
    f'</div></section>',
    unsafe_allow_html=True
)

st.markdown('<div class="section-head"><div><div class="section-kicker">YOUR NEXT GREAT WATCH</div><h2 class="section-title">Find your kind of cinema.</h2><div class="section-sub">Choose a film you love. We’ll find what feels right next.</div></div></div>', unsafe_allow_html=True)
st.markdown('<div class="search-panel">', unsafe_allow_html=True)
with st.form("movie_search", clear_on_submit=False):
    c1, c2 = st.columns([5, 1], vertical_alignment="bottom")
    with c1:
        selected_title = st.selectbox(
            "Choose a movie",
            options=titles,
            index=default_idx,
            label_visibility="collapsed",
            placeholder="Search a movie…",
        )
    with c2:
        submitted = st.form_submit_button("DISCOVER  →", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

if submitted:
    matches = movies.index[movies["title"] == selected_title].tolist()
    if matches:
        movie_index = matches[0]
        distances = similarity[movie_index]
        ranked = sorted(enumerate(distances), key=lambda item: item[1], reverse=True)
        ranked = [(idx, score) for idx, score in ranked if idx != movie_index][:5]

        st.markdown(
            f'<div class="section-head"><div><div class="section-kicker">SELECTED FOR YOU</div>'
            f'<h2 class="section-title">Because you liked {escape(selected_title)}.</h2>'
            f'<div class="section-sub">Five films matched by story, genres, cast and themes.</div></div></div>',
            unsafe_allow_html=True
        )
        if ranked:
            cols = st.columns(5, gap="medium")
            for rank, ((movie_idx, score), col) in enumerate(zip(ranked, cols), start=1):
                with col:
                    render_card(movies.iloc[movie_idx].to_dict(), rank)
        else:
            st.info("No similar films were found for this title.")
    else:
        st.warning("That title could not be found in the catalogue.")
else:
    # Initial catalogue row gives the page a finished streaming-service feel.
    popular = movies.sort_values("popularity", ascending=False).head(5) if "popularity" in movies.columns else movies.head(5)
    st.markdown(
        '<div class="section-head"><div><div class="section-kicker">A PLACE TO BEGIN</div>'
        '<h2 class="section-title">Popular in the collection.</h2>'
        '<div class="section-sub">A few titles to get your next movie night started.</div></div></div>',
        unsafe_allow_html=True
    )
    cols = st.columns(5, gap="medium")
    for i, (_, movie) in enumerate(popular.iterrows()):
        with cols[i]:
            render_card(movie.to_dict(), i + 1)

if not TMDB_KEY:
    st.caption("Artwork tip: add your TMDB API key in .streamlit/secrets.toml to load real movie posters and cinematic backdrops.")
st.markdown('<div class="footer">GILDED CINEMA &nbsp;·&nbsp; CONTENT-BASED RECOMMENDATIONS &nbsp;·&nbsp; POWERED BY YOUR TMDB 5000 MODEL</div>', unsafe_allow_html=True)
