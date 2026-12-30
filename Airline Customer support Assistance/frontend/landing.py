
import streamlit as st

st.markdown(
    """
    <style>
    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: 700;
        margin-top: 65px;
        margin-bottom: 10px;
    }

    .sub-title {
        text-align: center;
        color: #94A3B8;
        font-size: 17px;
        margin-bottom: 45px;
    }

    div.stButton > button {
        width: 100%;
        height: 48px;
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="main-title">✈️ Airline Support Assistance</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="sub-title">'
    'Your centralised airline customer support platform'
    '</div>',
    unsafe_allow_html=True,
)

_, center, _ = st.columns([1, 2, 1])

with center:
    customer_col, airline_col = st.columns(2, gap="large")

    with customer_col:
        st.markdown("### 👤 Customer")
        st.write(
            "Ask policy questions, submit complaints "
            "and track support tickets."
        )

        if st.button("Continue as Customer", key="landing_customer"):
            st.switch_page("customer_app.py")

    with airline_col:
        st.markdown("### ✈️ Airline Member")
        st.write(
            "View airline tickets and submit customer responses."
        )

        if st.button(
            "Continue as Airline Member",
            key="landing_airline",
        ):
            st.switch_page("airline.py")

st.divider()

st.caption(
    "Airline Support Assistance | Customer & Airline Support Portal"
)
