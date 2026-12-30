
import streamlit as st

from api_client import (
    ask_assistant,
    create_customer_ticket,
    lookup_customer_ticket,
    add_customer_followup,
)


st.set_page_config(
    page_title="Airline Support Assistant",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Airline Support Assistant")
st.caption(
    "Get airline policy information and manage your support requests."
)


# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

if "customer_ticket" not in st.session_state:
    st.session_state["customer_ticket"] = None

if "tracked_ticket_number" not in st.session_state:
    st.session_state["tracked_ticket_number"] = ""

if "tracked_email_id" not in st.session_state:
    st.session_state["tracked_email_id"] = ""

if "followup_counter" not in st.session_state:
    st.session_state["followup_counter"] = 0


# --------------------------------------------------
# AI POLICY ASSISTANT
# --------------------------------------------------

def show_assistant():

    st.subheader("Ask an Airline Policy Question")

    question = st.text_area(
        "What would you like to know?",
        placeholder="Example: What are the lounge access benefits for Star Alliance Gold members?",
        max_chars=2000
    )

    if st.button("Ask Assistant", key="ask_assistant"):

        if not question.strip():
            st.warning("Please enter your question.")
            return

        with st.spinner("Searching airline policy documents..."):

            try:
                result = ask_assistant(question.strip())

                st.markdown("### Assistant Response")
                st.write(result.get("answer", "No response received."))

            except Exception as error:
                st.error(str(error))


# --------------------------------------------------
# CREATE CUSTOMER TICKET
# --------------------------------------------------

def show_ticket_creation():

    st.subheader("Submit a Complaint")

    with st.form("ticket_creation_form"):

        name = st.text_input("Full Name")

        email_id = st.text_input("Email Address")

        airline_code = st.text_input(
            "Airline Code",
            max_chars=2,
            placeholder="Example: AI"
        )

        issue_category = st.selectbox(
            "Issue Category",
            [
                "MISTREATMENT",
                "LOST_ITEM",
                "CABIN_FACILITY",
                "INFLIGHT_SERVICE",
                "FLIGHT_SPECIFIC_OTHER",
                "Baggage Charge"
                "OTHER",
            ]
        )

        issue_description = st.text_area(
            "Describe Your Issue",
            max_chars=3000
        )

        flight_number = st.text_input(
            "Flight Number",
            placeholder="Example: AI202"
        )

        ffp_status = st.selectbox(
            "Frequent Flyer Programme Status",
            [
                "NOT_A_MEMBER",
                "MEMBER",
                "SILVER",
                "GOLD",
            ]
        )

        date_of_travel = st.date_input("Date of Travel")

        submitted = st.form_submit_button("Submit Complaint")

    if submitted:

        if not all([
            name.strip(),
            email_id.strip(),
            airline_code.strip(),
            issue_description.strip(),
            flight_number.strip(),
        ]):
            st.warning("Please complete all required fields.")
            return

        ticket_data = {
            "name": name.strip(),
            "email_id": email_id.strip(),
            "airline_code": airline_code.strip().upper(),
            "issue_category": issue_category,
            "issue_description": issue_description.strip(),
            "flight_number": flight_number.strip().upper(),
            "ffp_status": ffp_status,
            "date_of_travel": date_of_travel.isoformat(),
        }

        with st.spinner("Submitting your complaint..."):

            try:
                result = create_customer_ticket(ticket_data)

                st.success("Your complaint has been submitted.")

                st.info(
                    f"Your ticket number: "
                    f"{result.get('ticket_number', 'Not available')}"
                )

                st.write(
                    f"Current status: "
                    f"{result.get('status', 'Not available')}"
                )

            except Exception as error:
                st.error(str(error))


# --------------------------------------------------
# TRACK EXISTING TICKET
# --------------------------------------------------

def show_ticket_tracking():

    st.subheader("Track Your Support Ticket")

    # Ticket lookup form

    with st.form("ticket_lookup_form"):

        ticket_number = st.text_input(
            "Ticket Number",
            placeholder="Example: SR-10001"
        )

        email_id = st.text_input("Registered Email Address")

        lookup_submitted = st.form_submit_button("Track Ticket")

    if lookup_submitted:

        # Clear previously displayed ticket before a new lookup

        st.session_state["customer_ticket"] = None
        st.session_state["tracked_ticket_number"] = ""
        st.session_state["tracked_email_id"] = ""

        if not ticket_number.strip() or not email_id.strip():
            st.warning("Enter both ticket number and email address.")
            return

        try:
            result = lookup_customer_ticket(
                ticket_number.strip(),
                email_id.strip()
            )
            

            # Save lookup details for follow-up

            st.session_state["customer_ticket"] = result['ticket']
            st.session_state["customer_ticket"]["messages"] = result.get("messages", [])
            st.session_state["tracked_ticket_number"] = ticket_number.strip()
            st.session_state["tracked_email_id"] = email_id.strip()

        except Exception as error:
            st.error(str(error))
            return

    ticket = st.session_state.get("customer_ticket")

    if not ticket:
        return

    # Ticket details

    st.divider()
    st.markdown("### Ticket Details")

    st.write(f"Ticket Number: {ticket.get('ticket_number', 'N/A')}")
    st.write(f"Airline: {ticket.get('airline_code', 'N/A')}")
    st.write(f"Category: {ticket.get('issue_category', 'N/A')}")
    st.write(f"Issue: {ticket.get('issue_description', 'N/A')}")

    status = ticket.get("status", "N/A")

    st.write(f"**Current Status: {status}**")

    if status == "AWAITING_AIRLINE_RESPONSE":
        st.info("Your complaint is awaiting a response from the airline.")

    elif status == "AWAITING_CUSTOMER_RESPONSE":
        st.success("The airline has responded. Please review the conversation.")

    elif status == "RESOLVED":
        st.success("Your complaint has been resolved.")

    elif status == "CLOSED":
        st.info("This support ticket is closed.")

    # Conversation

    st.markdown("### Conversation")

    messages = ticket.get("messages", [])

    if messages:

        for message in messages:

            sender = message.get("sender_type", "SYSTEM")
            content = message.get("messages", "")

            with st.chat_message(
                "assistant" if sender in ["AIRLINE", "SYSTEM"] else "user"
            ):
                st.caption(sender)
                st.write(content)

    else:
        st.info("No conversation messages available.")

    # Customer follow-up

    if status not in ["CLOSED", "RESOLVED"]:

        st.markdown("### Send a Follow-up")

        followup_message = st.text_area(
            "Your Message",
            key=f"customer_followup_message_{st.session_state['followup_counter']}"
        )

        if st.button("Send Follow-up", key="send_customer_followup"):

            if not followup_message.strip():
                st.warning("Please enter your message.")

            elif not st.session_state["tracked_ticket_number"] or not st.session_state["tracked_email_id"]:
                st.error("Please track your ticket again before sending a follow-up.")

            else:

                try:
                    add_customer_followup(
                        ticket_number=st.session_state["tracked_ticket_number"],
                        email_id=st.session_state["tracked_email_id"],
                        message=followup_message.strip()
                    )

                    st.success("Follow-up submitted successfully.")

                    # Refresh ticket details and conversation

                    updated_ticket = lookup_customer_ticket(
                        st.session_state["tracked_ticket_number"],
                        st.session_state["tracked_email_id"]
                    )

                    st.session_state["customer_ticket"] = updated_ticket

                    # Create a fresh text area on rerun

                    st.session_state["followup_counter"] += 1

                    st.rerun()

                except Exception as error:
                    st.error(str(error))


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs(
    [
        "Policy Assistant",
        "Submit Complaint",
        "Track Ticket",
    ]
)

with tab1:
    show_assistant()

with tab2:
    show_ticket_creation()

with tab3:
    show_ticket_tracking()
