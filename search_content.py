import streamlit as st
from streamlit_app import search_by_title, unpack_movie, format_results, unique_years, unique_genres

st.set_page_config(page_title="Search for movies", layout="wide")
st.session_state["search_results"] = []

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

def load_movies_grid(results, n_cols):
    for i in range(0, len(results), n_cols):
        cols = st.columns(n_cols)
        for j, movie in enumerate(results[i:i + n_cols]):
            with cols[j]:
                id, title, genres = unpack_movie([movie])
                movie_card(id, title, genres)

st.title("Search for movies")

with st.expander("Filters", expanded=True):
    with st.form("search_content_form", clear_on_submit=True, border=False):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Search by title", key="title_search")
        with col2:
            year = st.slider("Release years",
                            unique_years[0]-1, unique_years[len(unique_years)-1]+1,
                            (unique_years[0]-1, unique_years[len(unique_years)-1]+1),
                            key="year_search")
        genres = st.multiselect("Genres",
                                list(unique_genres),
                                key="genres_search")
        search_button = st.form_submit_button("Search", width=100)
    # st.button("Clear filters", width=150, type="primary")

if search_button:
    with st.container(border = True):
        st.subheader("Results")
        if genres == []:
            genres = unique_genres
        st.session_state["search_results"] = format_results(search_by_title(title, year[0], year[1], genres))

        load_movies_grid(st.session_state["search_results"], 6)