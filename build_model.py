import ast
import pickle
from pathlib import Path

import pandas as pd
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MOVIES_FILE = DATA_DIR / "tmdb_5000_movies.csv"
CREDITS_FILE = DATA_DIR / "tmdb_5000_credits.csv"
OUTPUT_FILE = BASE_DIR / "movie_recommender.pkl"


def parse_names(value, limit=None):
    if not isinstance(value, str) or not value.strip():
        return []
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return []
    names = []
    for item in parsed:
        if isinstance(item, dict) and item.get("name"):
            names.append(str(item["name"]).replace(" ", ""))
            if limit is not None and len(names) >= limit:
                break
    return names


def main():
    if not MOVIES_FILE.exists() or not CREDITS_FILE.exists():
        raise FileNotFoundError(
            "Place tmdb_5000_movies.csv and tmdb_5000_credits.csv inside the data/ folder."
        )

    movies = pd.read_csv(MOVIES_FILE)
    credits = pd.read_csv(CREDITS_FILE)
    credits = credits.drop(columns=["title"], errors="ignore")
    movies = movies.merge(credits, left_on="id", right_on="movie_id", how="inner")

    movies["overview"] = movies["overview"].fillna("")
    movies["tagline"] = movies["tagline"].fillna("") if "tagline" in movies else ""
    movies["description"] = movies["overview"] + " " + movies["tagline"]
    movies["genres_list"] = movies["genres"].apply(parse_names)
    movies["keywords_list"] = movies["keywords"].apply(parse_names)
    movies["cast_list"] = movies["cast"].apply(lambda x: parse_names(x, limit=3))
    movies["crew_list"] = movies["crew"].apply(lambda x: parse_names(x, limit=3))
    movies["description_words"] = movies["description"].apply(
        lambda x: x.split() if isinstance(x, str) else []
    )
    movies["tags"] = (
        movies["description_words"] + movies["genres_list"] +
        movies["keywords_list"] + movies["cast_list"] + movies["crew_list"]
    )
    movies["tags"] = movies["tags"].apply(lambda words: " ".join(words))

    stemmer = PorterStemmer()
    movies["tags"] = movies["tags"].apply(
        lambda value: " ".join(stemmer.stem(word) for word in value.split())
    )

    vectorizer = CountVectorizer(max_features=5000, stop_words="english")
    vectors = vectorizer.fit_transform(movies["tags"])
    similarity = cosine_similarity(vectors).astype("float32")

    movies["release_year"] = pd.to_datetime(
        movies["release_date"], errors="coerce"
    ).dt.year.astype("Int64").astype(str).replace("<NA>", "")

    # poster_path is optional in some copies of the TMDB dataset.
    if "poster_path" not in movies.columns:
        movies["poster_path"] = ""

    keep_columns = [
        "id", "title", "overview", "poster_path", "vote_average",
        "release_year", "genres_list", "tags"
    ]
    # Keep popularity for the initial homepage row when the source provides it.
    if "popularity" in movies.columns:
        keep_columns.append("popularity")

    display_movies = movies[keep_columns].copy()
    bundle = {
        "movies": display_movies,
        "similarity": similarity,
        "vectorizer": vectorizer,
    }
    with open(OUTPUT_FILE, "wb") as file:
        pickle.dump(bundle, file, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"Saved {len(display_movies)} movies to {OUTPUT_FILE}")
    print(f"Similarity matrix shape: {similarity.shape}")
    print(f"Poster paths available: {int(display_movies['poster_path'].fillna('').ne('').sum())}")


if __name__ == "__main__":
    main()
