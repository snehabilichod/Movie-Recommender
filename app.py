import streamlit as st
import pickle
import pandas as pd
import requests

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Sneha's Sneha's Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

# -----------------------------
# DARK NETFLIX STYLE UI
# -----------------------------
st.markdown("""
<style>

.stApp {
    background-color: #0b0b0b;
    color: white;
}

h1, h2, h3 {
    color: #e50914;
    text-align: center;
}

.movie-title {
    text-align: center;
    font-size: 13px;
    color: #ffffff;
    margin-top: 5px;
    height: 40px;
    overflow: hidden;
}

img {
    border-radius: 12px;
    transition: 0.3s;
    cursor: pointer;
}

img:hover {
    transform: scale(1.08);
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# API CONFIG
# -----------------------------
API_KEY = "67afda0bc3f5cd1dd7708334bcd99e19"
BASE_URL = "https://api.themoviedb.org/3/movie/"
IMG = "https://image.tmdb.org/t/p/w300"

# -----------------------------
# LOAD DATA
# -----------------------------
movies_dict = pickle.load(open("movie_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open("similarity.pkl", "rb"))

# -----------------------------
# SAFE API CALL (CACHED)
# -----------------------------
@st.cache_data
def get_movie_data(movie_id):
    try:
        url = f"{BASE_URL}{movie_id}?api_key={API_KEY}"
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            return {}

        return response.json()

    except:
        return {}

# -----------------------------
# FETCH POSTER SAFE
# -----------------------------
def fetch_poster(movie_id):
    data = get_movie_data(movie_id)

    poster_path = data.get("poster_path")

    if not poster_path:
        return "https://via.placeholder.com/300x450?text=No+Image"

    return IMG + poster_path

# -----------------------------
# RECOMMEND FUNCTION
# -----------------------------
def recommend(movie):
    if movie not in movies["title"].values:
        return [], []

    idx = movies[movies["title"] == movie].index[0]

    distances = similarity[idx]
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    names, posters = [], []

    for i in movie_list:
        movie_idx = i[0]

        names.append(movies.iloc[movie_idx].title)
        movie_id = movies.iloc[movie_idx].movie_id
        posters.append(fetch_poster(movie_id))

    return names, posters

# -----------------------------
# TOP RATED (SAFE)
# -----------------------------
@st.cache_data
def top_rated():
    try:
        url = f"https://api.themoviedb.org/3/movie/top_rated?api_key={API_KEY}"
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            return [], []

        data = response.json().get("results", [])[:5]

        names, posters = [], []

        for m in data:
            names.append(m.get("title", "Unknown"))
            posters.append(IMG + m.get("poster_path", ""))

        return names, posters

    except:
        return [], []

# -----------------------------
# YOU MAY LIKE (SAFE)
# -----------------------------
def you_may_like(movie):
    if movie not in movies["title"].values:
        return [], []

    idx = movies[movies["title"] == movie].index[0]

    distances = similarity[idx]
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[6:11]

    names, posters = [], []

    for i in movie_list:
        movie_idx = i[0]

        names.append(movies.iloc[movie_idx].title)
        movie_id = movies.iloc[movie_idx].movie_id
        posters.append(fetch_poster(movie_id))

    return names, posters

# -----------------------------
# UI HEADER
# -----------------------------
st.title("🎬 Movie Recommender System")

selected_movie = st.selectbox("Search a movie", movies["title"].values)

# -----------------------------
# MAIN BUTTON
# -----------------------------
if st.button("Recommend"):

    rec_names, rec_posters = recommend(selected_movie)
    like_names, like_posters = you_may_like(selected_movie)
    top_names, top_posters = top_rated()

    # -------------------------
    # RECOMMENDED
    # -------------------------
    st.markdown("## 🔥 Recommended Movies")

    cols = st.columns(5)

    for i in range(len(rec_names)):
        with cols[i]:
            st.image(rec_posters[i], use_container_width=True)
            st.markdown(f"<div class='movie-title'>{rec_names[i]}</div>",
                        unsafe_allow_html=True)

    st.write("")

    # -------------------------
    # YOU MAY LIKE
    # -------------------------
    st.markdown("## 🍿 Movies You May Like")

    cols2 = st.columns(5)

    for i in range(len(like_names)):
        with cols2[i]:
            st.image(like_posters[i], use_container_width=True)
            st.markdown(f"<div class='movie-title'>{like_names[i]}</div>",
                        unsafe_allow_html=True)

    st.write("")

    # -------------------------
    # TOP RATED
    # -------------------------
    st.markdown("## ⭐ Top Rated Movies")

    cols3 = st.columns(5)

    for i in range(len(top_names)):
        with cols3[i]:
            st.image(top_posters[i], use_container_width=True)
            st.markdown(f"<div class='movie-title'>{top_names[i]}</div>",
                        unsafe_allow_html=True)