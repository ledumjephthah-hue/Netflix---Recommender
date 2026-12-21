# Netflix---Recommender Engine

A content-based recommender for Netflix movies and TV shows, with a Streamlit web app. Pick a title and the app returns the five most similar titles, shown as cards with posters, genres and descriptions.

## What it does

- Recommends movies and TV shows separately, so a movie only ever gets movie recommendations.
- Measures similarity from shared cast, director, country, genre and age rating.
- Shows the results as cards with a poster, title, release year, genres and description.

## Dataset

[Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) from Kaggle (`netflix_titles.csv`). The file lists each title with its type, director, cast, country, release year, age rating, genres and description.

Cleaning applied:

- Rows missing any value are dropped, except for director, which is missing for many titles.
- After cleaning: 7,290 titles (5,277 movies and 2,013 TV shows).

## How it works

1. **Split** the data into movies and TV shows.
2. **Binary matrices:** each feature (cast, director, country, genre, age rating) is turned into a table of 1s and 0s, with one column per actor, director, country, genre or rating.
3. **Normalise and combine:** each feature is scaled so that a title with many actors doesn't outweigh its single country, then the features are joined into one vector per title. Weights are equal by default.
4. **Cosine similarity:** the chosen title's vector is compared with every other title in the same group, and the five closest are returned.

### Design decisions

- **Director is used for movies only.** It's missing for 1,866 of 2,013 TV shows (about 93%), against 92 of 5,277 movies, so it can't separate most TV shows.
- Missing directors in the movie data are treated as "no director information" (a row of zeros), not as a shared "Unknown" value.
- The `rating` column is the age rating (such as TV-MA or PG-13), not a viewer score.
- Descriptions are not used by the recommender, which leaves them available for evaluating relevance.

## Run it locally

Requires Python 3.9 or later.

```bash
pip install streamlit pandas numpy scipy scikit-learn requests
streamlit run app.py
```

The app opens at `http://localhost:8501`.

### Posters (TMDB)

Posters come from the [TMDB API](https://www.themoviedb.org/) and need an internet connection. Create a free TMDB account, copy your **API Read Access Token**, and save it in `.streamlit/secrets.toml`:

```toml
TMDB_TOKEN = "your-token-here"
```

Keep this file out of version control. It is listed in `.gitignore`. Without the token the app still works but shows "No poster" for every title.

## Deploy

1. Push `app.py`, `netflix_titles.csv` and `requirements.txt` to GitHub.
2. Create an app on [Streamlit Community Cloud](https://share.streamlit.io) and choose `app.py` as the main file.
3. Add `TMDB_TOKEN = "your-token-here"` in the app's **Settings → Secrets**.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Streamlit app: data cleaning, features, similarity and interface |
| `netflix_titles.csv` | Kaggle dataset |
| `requirements.txt` | Python libraries for deployment |

## Limitations

- The dataset has no user ratings or viewing history, so the system recommends from title features only and can't learn what people prefer.
- It only matches exact values. Two different actors or neighbouring countries are treated as unrelated.
- Many titles can tie on score, so lower-ranked results depend partly on their order in the data.
- Recommendations are limited to titles in the dataset, which runs only to 2021, and to rows left after cleaning.
- Poster matching is by title and year, so a few titles may show the wrong poster or none.

## Credits

- Dataset: [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) by Shivam Bansal, on Kaggle.
- Posters provided by TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB.
