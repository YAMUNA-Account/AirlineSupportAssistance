
import streamlit as st
from api_client import airline_member_login, airline_member_signup
from api_client import get_airline_tickets, submit_airline_response


st.set_page_config(
    page_title="Airline Member Portal",
    page_icon="✈️",
    layout="centered",
)

st.title("✈️ Airline Member Portal")
st.caption("Sign in to manage your airline support tickets.")

if "airline_token" not in st.session_state:
    st.session_state.airline_token = None

if "show_signup" not in st.session_state:
    st.session_state.show_signup = False


if not st.session_state.airline_token:

    if not st.session_state.show_signup:

        st.subheader("Login")

        with st.form("airline_login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            login_clicked = st.form_submit_button(
                "Login",
                use_container_width=True,
            )

        if login_clicked:
            if not username or not password:
                st.warning("Please enter username and password.")
            else:
                try:
                    result = airline_member_login(
                        username=username,
                        password=password,
                    )

                    st.session_state.airline_token = result["access_token"]
                    st.success("Login successful!")
                    st.rerun()

                except Exception as exc:
                    st.error(f"Login failed: {exc}")

        st.divider()
        st.write("Don't have an account?")

        if st.button("Sign up", key="airline_open_signup"):
            st.session_state.show_signup = True
            st.rerun()

    else:

        st.subheader("Create Airline Member Account")

        with st.form("airline_signup_form"):

            airline_code = st.text_input("Airline Code")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
            )

            signup_clicked = st.form_submit_button(
                "Create Account",
                use_container_width=True,
            )

        if signup_clicked:

            airline_code = airline_code.strip().upper()
            username = username.strip()

            if not all([
                airline_code,
                username,
                password,
                confirm_password,
            ]):
                st.warning("Please fill in all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    result = airline_member_signup(
                        airline_code=airline_code,
                        username=username,
                        password=password,
                    )

                    st.success(
                        "Account created successfully! Please log in."
                    )

                    st.session_state.show_signup = False
                    st.rerun()

                except Exception as exc:
                    st.error(f"Registration failed: {exc}")

        st.divider()

        if st.button(
            "Already have an account? Login",
            key="airline_back_to_login",
        ):
            st.session_state.show_signup = False
            st.rerun()

else:
    st.success("You are logged in.")

    token = st.session_state.airline_token

    st.subheader("Airline Support Dashboard")
    try:
        tickets = get_airline_tickets(token)

        if not tickets:
            st.info("No tickets available for your airline.")

        else:
            for ticket in tickets:

                with st.expander(
                    f"Ticket: {ticket['ticket_number']} | "
                    f"Status: {ticket['status']}"
                ):
                    st.write("Customer:", ticket.get("customer_name"))
                    st.write("Email:", ticket.get("email_id"))
                    st.write("Category:", ticket.get("issue_category"))
                    st.write("Issue:", ticket.get("issue_description"))
                    st.write("Flight:", ticket.get("flight_number"))

                    response = st.text_area(
                        "Airline Response",
                        key=f"response_{ticket['id']}",
                    )

                    if st.button(
                        "Submit Response",
                        key=f"submit_{ticket['id']}",
                    ):
                        if not response.strip():
                            st.warning("Please enter a response.")
                        else:
                            submit_airline_response(
                                ticket_id=ticket["id"],
                                token=token,
                                response=response,
                            )

                            st.success("Response submitted successfully.")
                            st.rerun()

    except Exception as exc:
        st.error(f"Unable to load tickets: {exc}")

    st.divider()

    if st.button("Logout", key="airline_logout"):
        st.session_state.airline_token = None
        st.rerun()