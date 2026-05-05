import numpy as np
import pandas as pd
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import NearestNeighbors

# ===============================
# Extract
# ===============================

movies = pd.read_csv("ml-1m/movies.csv", delimiter="::",encoding="latin-1", engine="python")
print("Loaded movies table")
print(movies.head())

users = pd.read_csv("ml-1m/users.csv", delimiter="::", encoding="latin-1", engine="python")
print("\nLoaded users table")
print(users.head())

ratings = pd.read_csv("ml-1m/ratings.csv", delimiter="::", encoding="latin-1", engine="python")
print("\nLoaded ratings table")
print(ratings.head())

# ===============================
# Transform
# ===============================

# Movies table cleaning
def find_year(title):
  year_pattern = re.compile('\((?P<year>\d{4})\)$')
  year = year_pattern.search(title).group("year")
  return year

def find_title(title):
  title_pattern = re.compile('^(?P<title>[\s\S]+)\s\(')
  title = title_pattern.search(title).group("title")
  return title

def clean_title(title):
  title = re.sub('[^a-zA-Z0-9\s]', "", title)
  title = title.lower()
  return title

def split_genres(genres): return genres.split("|")

movies["year"] = (movies["title"].apply(find_year)).astype("int64")
movies["clean_title"] = movies["title"].apply(find_title)
movies["clean_title"] = movies["clean_title"].apply(clean_title)
movies["genres"] = movies["genres"].apply(split_genres)

print("\nCleaned movies table")
print(movies.head())

# Exported for filtering
unique_genres = movies["genres"].explode().sort_values().unique()
unique_years = movies["year"].sort_values().unique()

# ===============================
# Load
# ===============================

ratings_matrix = ratings.pivot_table(values="rating",columns="userId",index="movieId").fillna(0)
print("Loaded ratings matrix")
print("\nShape of ratings matrix: ", ratings_matrix.shape)
print(ratings_matrix.head())

# ===============================
# Process
# ===============================

# Set up search by title
vectorizer = TfidfVectorizer(ngram_range=(1,2))
tfidf = vectorizer.fit_transform(movies["clean_title"])

# Train model to find nearest movies based on other user ratings
nn_model = NearestNeighbors(metric='cosine')
nn_model.fit(ratings_matrix)

# -------------------------------

# Search functions
def search_by_title(title, year1=1918, year2=2001, genres=[unique_genres]):
    title = clean_title(title)
    query_vec = vectorizer.transform([title])
    similarity = cosine_similarity(query_vec, tfidf).flatten()
    indices = np.argpartition(similarity, -100)[-100:]
    results = movies.iloc[indices].iloc[::-1]

    results = results[(results["year"] > year1) & (results["year"] < year2)]
    for row in results.itertuples():
      genre_match = np.isin(row.genres, genres)
      if not np.isin(True, genre_match):
        results = results[results["movieId"] != row.movieId]

    return results[["movieId", "title", "genres"]]

def search_user_to_user(movie, n_results=100):
    results = search_by_title(movie)
    movie_id = results.iloc[0]["movieId"]

    similar_users = ratings[(ratings["movieId"] == movie_id) & (ratings["rating"] > 4)]["userId"].unique()
    similar_user_recs = ratings[(ratings["userId"].isin(similar_users)) & (ratings["rating"] > 4)]["movieId"]
    similar_user_recs = similar_user_recs.value_counts() / len(similar_users)

    similar_user_recs = similar_user_recs[similar_user_recs > .10]
    all_users = ratings[(ratings["movieId"].isin(similar_user_recs.index)) & (ratings["rating"] > 4)]
    all_user_recs = all_users["movieId"].value_counts() / len(all_users["userId"].unique())
    rec_percentages = pd.concat([similar_user_recs, all_user_recs], axis=1)
    rec_percentages.columns = ["similar", "all"]

    rec_percentages["score"] = rec_percentages["similar"] / rec_percentages["all"]
    rec_percentages = rec_percentages.sort_values("score", ascending=False)

    return rec_percentages.head(n_results).merge(movies, left_index=True, right_on="movieId")[["movieId", "title", "genres"]]

# Recommendation functions
def recommend(hist, n_recs=100):
    history = np.array([list(ratings_matrix.loc[id]) for id in hist])  # Grab ids from titles
    distance, neighbors = nn_model.kneighbors([np.average(history, axis=0)], n_neighbors=n_recs + len(hist))
    rec_movie_ids = [ratings_matrix.iloc[i].name for i in neighbors[0]]  # Find movie ID from ratings matrix
    recs = [movies.loc[movies["movieId"] == id].to_numpy().tolist()
            for id in rec_movie_ids if id not in hist]  # Grab titles from ids
    return recs

# Testing

print("Testing search by title")
print(search_by_title("story toy"))

print("Testing search by other user likes")
print(search_user_to_user("story toy"))

print("Testing recommendations")
print(recommend([3114]))

# ===============================
# Serve
# ===============================
def unpack_movie(movie):
    id = movie[0][0]
    title = movie[0][1]
    genres = movie[0][2]
    genres_string = genres
    if isinstance(genres, list):
      genres_string = ", ".join(genres)
    return id, title, genres_string

def load_movie(movie_id):
    movie = movies.loc[movies["movieId"]==movie_id].to_numpy().tolist()
    return unpack_movie(movie)

def format_results(results):
    formatted_results = []
    for i in range(0,len(results)):
      formatted_results.append(unpack_movie([results.iloc[i].tolist()]))
    return formatted_results

print(load_movie(1))