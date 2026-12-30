
import streamlit as st

st.set_page_config(
    page_title="Airline Support Assistance",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

landing_page = st.Page(
    "landing.py",
    title="Home",
    icon=":material/home:",
    default=True,
)

customer_page = st.Page(
    "customer_app.py",
    title="Customer Portal",
    icon=":material/person:",
)

airline_page = st.Page(
    "airline.py",
    title="Airline Member Portal",
    icon=":material/flight:",
)

navigation = st.navigation(
    {
        "Main": [landing_page],
        "Portals": [customer_page, airline_page],
    },
    position="hidden",
)

navigation.run()
