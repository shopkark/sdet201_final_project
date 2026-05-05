import streamlit as st
from streamlit_app import load_movie
import time

st.set_page_config(page_title="Home page", layout="wide")

if "history" not in st.session_state:
    st.session_state["history"] = []

def movie_card(id, title, genres):
    with st.container(border = True, horizontal_alignment="center"):
        st.subheader(title)
        st.text(genres)
        if st.button("Remove from history", key=f"add_{id}"):
            if id in st.session_state["history"]:
                st.session_state["history"].remove(id)
                st.text("Removed successfully.")
                time.sleep(1)
                st.rerun()
            else:
                st.text("Failed to remove.")

def load_movies_grid(history, n_cols):
    for i in range(0, len(history), n_cols):
        cols = st.columns(n_cols)
        for j, movie_id in enumerate(history[i:i + n_cols]):
            with cols[j]:
                id, title, genres = load_movie(int(movie_id))
                movie_card(id, title, genres)

st.title("Home")

with st.container(border = True):
    st.subheader("Movie history")

    if "history" in st.session_state and st.session_state["history"] != []:
        load_movies_grid(st.session_state["history"], 6)
        # for i in st.session_state["history"]:
        #     id, title, genre = load_movie(int(i))
        #     movie_card(id, title, genre)

    else:
        st.text("Looks like you don't have a movie history.")
        st.text("Head to the search page to find some movies you like!")