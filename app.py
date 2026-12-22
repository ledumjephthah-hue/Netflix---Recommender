import numpy as np
import pandas as pd
import streamlit as st
import requests
from scipy.sparse import hstack, csr_matrix
from sklearn.preprocessing import MultiLabelBinarizer, normalize
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(layout="wide", page_title="Netflix Recommender")

FEATURES = ["cast", "director", "country", "listed_in", "rating"]

def to_list(value):
    return [v.strip() for v in value.split(",") if v.strip()]

def embed(data, features):
    blocks = []
    for f in features:
        matrix = MultiLabelBinarizer(sparse_output=True).fit_transform(
            data[f].fillna("").apply(to_list))
        blocks.append(normalize(matrix.astype(float)))
    return csr_matrix(hstack(blocks))

@st.cache_resource  # runs once, not on every click
def load():
    df = pd.read_csv("netflix_titles.csv")
    df = df.dropna(subset=df.columns.drop("director"))
    result = {}
    for label, content_type in [("Movies", "Movie"), ("TV Shows", "TV Show")]:
        data = df[df["type"] == content_type].reset_index(drop=True)
        features = [f for f in FEATURES
                    if not (f == "director" and content_type == "TV Show")]
        result[label] = (data, embed(data, features))
    return result

@st.cache_data(show_spinner=False)
def get_poster(title, year, is_movie):
    kind = "movie" if is_movie else "tv"
    year_key = "year" if is_movie else "first_air_date_year"
    headers = {"Authorization": f"Bearer {st.secrets['TMDB_TOKEN']}"}
    for params in ({"query": title, year_key: int(year)}, {"query": title}):
        try:
            r = requests.get(f"https://api.themoviedb.org/3/search/{kind}",
                             params=params, headers=headers, timeout=10)
            for hit in r.json().get("results", []):
                if hit.get("poster_path"):
                    return "https://image.tmdb.org/t/p/w500" + hit["poster_path"]
        except Exception:
            pass
    return None
st.title("Netflix Recommender")

choice = st.radio("What are you looking for?", ["Movies", "TV Shows"], horizontal=True)
data, embeddings = load()[choice]

title = st.selectbox("Pick a title", sorted(data["title"]), index=None,
                     placeholder="Start typing...")

if title:
    i = data.index[data["title"] == title][0]
    selected = data.iloc[i]
    is_movie = choice == "Movies"

    # The title you picked
    left, right = st.columns([1, 4])
    with left:
        poster = get_poster(selected["title"], selected["release_year"], is_movie)
        if poster:
            st.image(poster)
        else:
            st.write("No poster")
    with right:
        st.markdown(f"**{selected['title']}** ({selected['release_year']})")
        st.caption(selected["listed_in"])
        st.write(selected["description"])

    st.divider()
    st.subheader("More like this")

    # The five recommendations
    scores = cosine_similarity(embeddings[[i]], embeddings)[0]
    top = [j for j in scores.argsort()[::-1] if j != i][:5]

    for col, j in zip(st.columns(5), top):
        row = data.iloc[j]
        with col:
            poster = get_poster(row["title"], row["release_year"], is_movie)
            if poster:
                st.image(poster)
            else:
                st.write("No poster")
            st.markdown(f"**{row['title']}** ({row['release_year']})")
            st.caption(row["listed_in"])
            st.write(row["description"])

st.caption("Posters provided by TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB.")
