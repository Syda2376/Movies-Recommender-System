# 🎬 Movie Recommender System

A content-based movie recommendation web app. Pick any movie from a list of ~4,800 titles and get the 5 most similar movies back, complete with posters.

**🔗 Live demo:** [movies-recommender-system-nzm2.onrender.com](https://movies-recommender-system-nzm2.onrender.com)

![Demo screenshot](screenshots/demo.png)

> Example: choosing **Avatar** recommends *Aliens vs Predator: Requiem*, *Aliens*, *Falcon Rising*, *Independence Day* and *Titan A.E.*

---

## ✨ Features

- Content-based recommendations using text similarity across plot, genres, keywords, cast and director
- Top 5 similar movies for any selected title
- Movie posters fetched live from the TMDB API
- Resilient API calls with automatic retries, timeouts and a fallback placeholder image
- Poster lookups cached with Streamlit for faster repeat requests
- Deployed on Render, with the large similarity matrix stored via Git LFS

## 🧠 How It Works

The project follows a simple pipeline: **data → preprocessing → model → website → deployment**.

### 1. Data
Built on the [TMDB 5000 Movies dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) (`tmdb_5000_movies.csv` and `tmdb_5000_credits.csv`), merged on movie title.

### 2. Preprocessing
- Kept only the useful columns: `movie_id`, `title`, `overview`, `genres`, `keywords`, `cast`, `crew`
- Dropped null and duplicate rows
- Parsed the JSON-like columns with `ast.literal_eval`
- Kept the **top 3 cast members** and the **director** only
- Removed spaces inside names (e.g. `Sam Worthington` → `SamWorthington`) so each person or genre is treated as a single token
- Combined everything into one `tags` column per movie, lowercased it, and applied **Porter stemming** (so *loving*, *loved* and *love* count as the same word)

### 3. Model
- **Vectorization:** Bag of Words with `CountVectorizer` (top 5,000 words, English stop words removed)
- **Similarity:** **Cosine similarity** between movie vectors. Cosine is preferred over Euclidean distance here because Euclidean distance becomes unreliable in high-dimensional (5,000-D) spaces.
- For a chosen movie, the 5 highest-scoring other movies are returned.

### 4. Web App
A [Streamlit](https://streamlit.io/) app (`app.py`) loads the pickled movie data and similarity matrix, and uses the TMDB API to fetch posters for the recommendations.

## 🛠️ Tech Stack

| Area | Tools |
|------|-------|
| Language | Python 3.13 |
| Data & ML | pandas, NumPy, scikit-learn, NLTK |
| Web app | Streamlit |
| API | TMDB API (via `requests`) |
| Deployment | Render, Git LFS |

## 📁 Project Structure

```
Movies-Recommender-System/
├── app.py              # Streamlit application
├── movies_dict.pkl     # Processed movie data (movie_id, title, tags)
├── similarity.pkl      # Precomputed cosine similarity matrix (stored with Git LFS)
├── requirements.txt    # Python dependencies
├── Procfile            # Start command for deployment
├── setup.sh            # Streamlit server config for deployment
├── .gitattributes      # Git LFS tracking for similarity.pkl
├── .gitignore
└── README.md
```

## 🚀 Run It Locally

**1. Clone the repository** (Git LFS is required because `similarity.pkl` is large)

```bash
git lfs install
git clone https://github.com/Syda2376/Movies-Recommender-System.git
cd Movies-Recommender-System
```

**2. Create a virtual environment and install dependencies**

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

**3. Add your TMDB API key**

Create a free account at [themoviedb.org](https://www.themoviedb.org/settings/api) to get a key, then set it as an environment variable:

```bash
set TMDB_API_KEY=your_api_key_here             # Windows (Command Prompt)
$env:TMDB_API_KEY="your_api_key_here"          # Windows (PowerShell)
export TMDB_API_KEY=your_api_key_here          # macOS / Linux
```

**4. Start the app**

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## ☁️ Deployment (Render)

1. Push the project to GitHub (with Git LFS tracking `similarity.pkl`)
2. Sign in to [Render](https://render.com/) with your GitHub account
3. Create a new **Web Service** and select this repository
4. Add `TMDB_API_KEY` under **Environment Variables**
5. Deploy

`Procfile` and `setup.sh` configure Streamlit to run on the port Render provides.

## 🔮 Future Improvements

- Hybrid recommendations that also use ratings and popularity
- Search-as-you-type and filters (genre, year, rating)
- Show movie details such as overview, cast and rating on click
- Try TF-IDF or embedding-based similarity for better results

## 🙏 Acknowledgements

- Movie data and posters from [TMDB](https://www.themoviedb.org/). This product uses the TMDB API but is not endorsed or certified by TMDB.
- Dataset: [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) on Kaggle.

## 👤 Author

**Sayeeda Fathima S** · [GitHub](https://github.com/Syda2376)
