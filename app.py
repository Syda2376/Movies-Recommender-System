import os
import pickle

import pandas as pd
import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Put your NEW (regenerated) TMDB key here, or set the TMDB_API_KEY environment variable
API_KEY = os.getenv("TMDB_API_KEY")
PLACEHOLDER = "https://via.placeholder.com/500x750?text=No+Poster"

# Session with automatic retries so a dropped connection doesn't crash the app
session = requests.Session()
retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    try:
        response = session.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": API_KEY, "language": "en-US"},
            timeout=10,
        )
        data = response.json()
        path = data.get("poster_path")
        if path:
            return "https://image.tmdb.org/t/p/w500/" + path
    except (requests.exceptions.RequestException, ValueError):
        pass
    return PLACEHOLDER


def recommend(movie):
    movie_index = movies[movies["title"] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_movies_posters


movies_dict = pickle.load(open("movies_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open("similarity.pkl", "rb"))

st.title("Movie Recommender System")
selected_movie_name = st.selectbox("Select a movie", movies["title"].values)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)
    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.text(name)
            st.image(poster)
