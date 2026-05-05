import streamlit as st
from streamlit_app import recommend, unpack_movie

st.set_page_config(page_title="Recommended movies", layout="wide")

@st.fragment
def movie_card(id, title, genres):
    with st.container(border = True, horizontal_alignment="center"):
        st.subheader(title)
        st.text(genres)
        if st.button("Add to history", key=f"add_{id}"):
            if str(id) in st.session_state["history"]:
                st.text("Already in history.")
            else:
                st.session_state["history"].append(id)
                st.text("Added successfully")

def load_movies_grid(recs, n_cols):
    for i in range(0, len(recs), n_cols):
        cols = st.columns(n_cols)
        for j, movie in enumerate(recs[i:i + n_cols]):
            with cols[j]:
                id, title, genres = unpack_movie(movie)
                movie_card(id, title, genres)

st.title("Recommended movies")

with st.container(border=True):
    if "history" in st.session_state and st.session_state["history"] != []:
        recs = recommend(st.session_state["history"])
        load_movies_grid(recs, 6)
    else:
        st.text("Looks like you don't have a movie history.")
        st.text("Head to the search page to find some movies you like!")