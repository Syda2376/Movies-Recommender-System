 ---------------------------------------------------------------
# Movie Recommender System (Streamlit app)
#
# Pick a movie from the dropdown and the app shows the 5 most
# similar movies along with their posters (fetched from TMDB).
#
# Requires:
#   - movies_dict.pkl : dictionary with movie data (title, movie_id, ...)
#   - similarity.pkl  : precomputed similarity matrix between movies
#   - TMDB_API_KEY    : environment variable holding your TMDB API key
# ---------------------------------------------------------------

import os
import pickle

import pandas as pd
import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Read the TMDB API key from an environment variable (never hardcode keys!)
API_KEY = os.getenv("TMDB_API_KEY")

# Image shown when a poster can't be fetched
PLACEHOLDER = "https://via.placeholder.com/500x750?text=No+Poster"

# Create a requests session that automatically retries failed requests,
# so a dropped connection or rate limit doesn't crash the app.
session = requests.Session()
retries = Retry(
    total=5,                                         # retry up to 5 times
    backoff_factor=1,                                # wait longer between each retry
    status_forcelist=[429, 500, 502, 503, 504],      # retry on these HTTP errors
)
session.mount("https://", HTTPAdapter(max_retries=retries))


@st.cache_data(show_spinner=False)  # cache results so each poster is fetched only once
def fetch_poster(movie_id):
    """Return the poster URL for a movie ID using the TMDB API.

    Falls back to a placeholder image if anything goes wrong.
    """
    try:
        # Request movie details from TMDB
        response = session.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": API_KEY, "language": "en-US"},
            timeout=10,  # don't hang forever if the server is slow
        )
        data = response.json()
        path = data.get("poster_path")

        # Build the full image URL if a poster exists
        if path:
            return "https://image.tmdb.org/t/p/w500/" + path
    except (requests.exceptions.RequestException, ValueError):
        # Network error or invalid JSON: ignore and use the placeholder
        pass
    return PLACEHOLDER


def recommend(movie):
    """Return the titles and posters of the 5 movies most similar to `movie`."""
    # Find the row index of the selected movie in the dataframe
    movie_index = movies[movies["title"] == movie].index[0]

    # Similarity scores between the selected movie and every other movie
    distances = similarity[movie_index]

    # Sort movies by similarity (highest first) and take the top 5,
    # skipping index 0 because that's the selected movie itself
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        # i is a (movie_index, similarity_score) pair
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_movies_posters


# ---------------- Load data ----------------

# Movie metadata saved as a dictionary, converted into a DataFrame
movies_dict = pickle.load(open("movies_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)

# Precomputed similarity matrix (how alike each pair of movies is)
similarity = pickle.load(open("similarity.pkl", "rb"))

# ---------------- User interface ----------------

st.title("Movie Recommender System")

# Dropdown listing every movie title
selected_movie_name = st.selectbox("Select a movie", movies["title"].values)

# When the button is clicked, show the recommendations
if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    # Create 5 side-by-side columns, one per recommended movie
    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.text(name)     # movie title
            st.image(poster)  # movie poster
