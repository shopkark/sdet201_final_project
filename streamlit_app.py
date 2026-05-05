import streamlit as st

st.set_page_config(layout="wide")

@st.cache_resource
def load_functions():
    from main import (search_by_title,
                      search_user_to_user,
                      recommend,
                      unpack_movie,
                      load_movie,
                      format_results,
                      unique_genres,
                      unique_years)
    return (search_by_title,
            search_user_to_user,
            recommend,
            unpack_movie,
            load_movie,
            format_results,
            unique_genres,
            unique_years)

(search_by_title,
    search_user_to_user,
    recommend,
    unpack_movie,
    load_movie,
    format_results,
    unique_genres,
    unique_years) = load_functions()

pages = [
    st.Page("home.py", title="Home"),
    st.Page("search_content.py", title="Search movies by content"),
    st.Page("search_user.py", title="Search movies others liked"),
    st.Page("recommendations.py", title="Recommended")
]

pg = st.navigation(pages, position="top")
pg.run()