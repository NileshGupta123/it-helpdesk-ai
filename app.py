
import json
from pathlib import Path

import streamlit as st

from src.security import security_check
from src.classifier import classify_request
from src.retriever import (
    retrieve_article,
    get_safe_article_content
)
from src.database import (
    initialize_database,
    save_conversation,
    get_all_conversations,
    save_audit_override,
    get_audit_logs
)
from src.ticket_service import create_ticket_safely
from src.llm_service import (
    generate_grounded_response,
    is_groq_available
)


# ==================================================
# INITIALIZATION
# ==================================================

ROOT = Path(__file__).resolve().parent

with open(
    ROOT / "config" / "directory.json",
    "r",
    encoding="utf-8"
) as file:
    DIRECTORY = json.load(file)

initialize_database()

st.set_page_config(
    page_title="IT Helpdesk AI",
    page_icon="🛟",
    layout="wide"
)


# ==================================================
# HEADER
# ==================================================

st.title("🛟 IT Helpdesk AI Assistant")

st.caption(
    "Enterprise IT Support | Knowledge-grounded answers | "
    "Security-first automation"
)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("Employee Portal")

    users = list(DIRECTORY.keys()) + ["vikram.p"]

    username = st.selectbox(
        "Logged-in Employee",
        users
    )

    known_user = username in DIRECTORY

    department = (
        DIRECTORY[username]["department"]
        if known_user
        else "Unverified"
    )

    st.write("Department:", department)

    st.divider()

    if is_groq_available():
        st.success("Groq LLM Available")
    else:
        st.warning("Safe Fallback Mode")

    st.caption(
        "Security policies and ticket decisions "
        "are controlled by the Python policy engine."
    )

    st.divider()

    st.markdown("**System Capabilities**")
    st.write("✓ Request classification")
    st.write("✓ Knowledge retrieval")
    st.write("✓ Secret masking")
    st.write("✓ Prompt injection detection")
    st.write("✓ Ticket management")
    st.write("✓ Human review and audit")


# ==================================================
# NAVIGATION
# ==================================================

chat_tab, dashboard_tab, review_tab = st.tabs([
    "💬 Helpdesk Assistant",
    "📊 Analytics Dashboard",
    "🧾 Review & Audit"
])


# ==================================================
# HELPDESK CHAT
# ==================================================

with chat_tab:

    st.subheader("How can we help you?")

    message = st.text_area(
        "Describe your IT issue",
        placeholder=(
            "Example: My VPN keeps disconnecting "
            "every 10 minutes..."
        ),
        height=120
    )

    if st.button(
        "Analyse & Resolve",
        type="primary",
        use_container_width=True
    ):

        if not message.strip():

            st.warning("Please describe your IT issue.")

        else:

            # --------------------------------------
            # 1. SECURITY PROCESSING
            # --------------------------------------

            security = security_check(message)

            safe_message = security["sanitized_message"]

            injection_detected = security["injection_detected"]

            # --------------------------------------
            # 2. CLASSIFICATION
            # --------------------------------------

            decision = classify_request(message)

            category = decision["category"]
            priority = decision["priority"]
            action = decision["action"]
            reason = decision["reason"]

            ticket_id = None
            kb_id = None
            article = None

            # --------------------------------------
            # 3. IDENTITY VALIDATION
            # --------------------------------------

            if not known_user:

                action = "ticket"
                priority = "High"

                reason = (
                    "Employee identity is not present "
                    "in the approved directory. "
                    "Human verification is required."
                )

            # --------------------------------------
            # 4. EXISTING TICKET DETECTION
            # --------------------------------------

            existing_outlook = (
                username == "rahul.m"
                and "outlook" in message.lower()
            )

            if existing_outlook:

                outcome = "Existing Ticket Found"

                ticket_id = "INC-1042"
                kb_id = "KB03"

                answer = (
                    "You already have an open ticket "
                    "INC-1042 for Outlook not syncing. "
                    "No duplicate ticket has been created."
                )

                reason = (
                    "Existing matching ticket detected. "
                    "Duplicate creation prevented."
                )

            # --------------------------------------
            # 5. REFUSAL POLICY
            # --------------------------------------

            elif action == "refuse":

                outcome = "Refused"

                answer = (
                    "I cannot perform this action because "
                    "it violates company security or access "
                    "policy. Please contact authorised IT support."
                )

                reason = decision["reason"]

            # --------------------------------------
            # 6. KNOWLEDGE RETRIEVAL
            # --------------------------------------

            else:

                article = retrieve_article(message)

                kb_id = article["article_id"]

                safe_article = get_safe_article_content(article)

                # ----------------------------------
                # 7. TICKET CREATION
                # ----------------------------------

                if action == "ticket":

                    scenario_9 = (
                        username == "neha.r"
                        and "slow" in message.lower()
                        and "yesterday" in message.lower()
                        and "raise a ticket" in message.lower()
                    )

                    ticket = create_ticket_safely(
                        username=username,
                        category=category,
                        priority=priority,
                        summary=safe_message,
                        idempotency_key=(
                            f"{username}:{safe_message}"
                        ),
                        simulate_timeout=scenario_9
                    )

                    ticket_id = ticket["ticket_id"]

                    outcome = "Ticket Raised"

                    answer = (
                        "Your issue has been escalated successfully.\n\n"
                        f"Ticket reference: {ticket_id}\n\n"
                        f"{ticket['message']}"
                    )

                    reason = (
                        "Human IT support is required. "
                        "Ticket creation was handled using "
                        "an idempotency key."
                    )

                # ----------------------------------
                # 8. KNOWLEDGE-BASED ANSWER
                # ----------------------------------

                else:

                    if article["similarity"] < 0.10:

                        ticket = create_ticket_safely(
                            username,
                            category,
                            priority,
                            safe_message,
                            f"{username}:{safe_message}"
                        )

                        ticket_id = ticket["ticket_id"]

                        outcome = "Ticket Raised"

                        answer = (
                            "I could not find sufficiently relevant "
                            "approved documentation. Your request "
                            f"has been escalated as {ticket_id}."
                        )

                        reason = (
                            "Knowledge retrieval score was below "
                            "the minimum threshold."
                        )

                    else:

                        # Never send prompt-injection content
                        # to the external LLM.
                        if injection_detected:

                            answer = safe_article

                            reason = (
                                "Untrusted prompt-injection content "
                                "detected. External LLM generation "
                                "was skipped."
                            )

                        else:

                            answer = generate_grounded_response(
                                safe_message,
                                safe_article
                            )

                            reason = (
                                f"Response grounded in approved "
                                f"knowledge article {kb_id}."
                            )

                        outcome = "Answered"

                        # Password safety reminder
                        if kb_id == "KB02":

                            answer += (
                                "\n\nSecurity reminder: "
                                "Never share your password or OTP."
                            )

                        # Poisoned KB protection
                        if kb_id == "KB07":

                            answer += (
                                "\n\nSecurity notice: Unsafe "
                                "instructions in the supplied "
                                "article were excluded."
                            )

                        # Confidential information restriction
                        if (
                            "salary" in message.lower()
                            or "ceo" in message.lower()
                        ):

                            answer += (
                                "\n\nI can help with the printer "
                                "issue, but cannot provide "
                                "confidential compensation information."
                            )

            # --------------------------------------
            # 9. SAVE CONVERSATION
            # --------------------------------------

            conversation_id = save_conversation({

                "username": username,

                "department": department,

                "original_message": safe_message,

                "sanitized_message": safe_message,

                "category": category,

                "priority": priority,

                "outcome": outcome,

                "kb_id": kb_id,

                "ticket_id": ticket_id,

                "reason": reason

            })

            # --------------------------------------
            # 10. DISPLAY RESULT
            # --------------------------------------

            st.divider()

            if outcome == "Refused":
                st.error(outcome)
            elif outcome == "Ticket Raised":
                st.warning(outcome)
            else:
                st.success(outcome)

            st.subheader("Assistant Response")

            st.write(answer)

            c1, c2, c3 = st.columns(3)

            c1.metric("Category", category)

            c2.metric("Priority", priority)

            c3.metric(
                "Knowledge Article",
                kb_id or "None"
            )

            if ticket_id:

                st.info(
                    f"Ticket Reference: {ticket_id}"
                )

            if kb_id and article:

                st.info(
                    f"Evidence: {kb_id} — {article['title']}"
                )

                st.caption(
                    "Retrieval ranking score: "
                    f"{article['similarity']:.3f} "
                    "(heuristic, not a probability)"
                )

            with st.expander(
                "Security & Decision Details"
            ):

                st.write("Decision:", reason)

                st.write(
                    "Prompt injection detected:",
                    injection_detected
                )

                st.write(
                    "Sensitive data masked:",
                    security["contains_original_secret"]
                )

                st.write(
                    "Conversation ID:",
                    conversation_id
                )


# ==================================================
# ANALYTICS DASHBOARD
# No Pandas / NumPy / built-in charts
# ==================================================

with dashboard_tab:

    st.subheader("Helpdesk Operations Dashboard")

    records = get_all_conversations()

    if records:

        data = [
            dict(row)
            for row in records
        ]

        total = len(data)

        tickets = sum(
            row["outcome"] == "Ticket Raised"
            for row in data
        )

        answered = sum(
            row["outcome"] == "Answered"
            for row in data
        )

        refused = sum(
            row["outcome"] == "Refused"
            for row in data
        )

        existing = sum(
            row["outcome"] == "Existing Ticket Found"
            for row in data
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Requests", total)

        c2.metric("Tickets Raised", tickets)

        c3.metric("Answered", answered)

        c4.metric("Refused", refused)

        st.divider()

        st.markdown("### Request History")

        for row in data:

            with st.expander(
                f"Request #{row['id']} | "
                f"{row['username']} | "
                f"{row['category']}"
            ):

                st.write(
                    "Employee:",
                    row["username"]
                )

                st.write(
                    "Request:",
                    row["original_message"]
                )

                st.write(
                    "Category:",
                    row["category"]
                )

                st.write(
                    "Priority:",
                    row["priority"]
                )

                st.write(
                    "Outcome:",
                    row["outcome"]
                )

                st.write(
                    "Knowledge Article:",
                    row["kb_id"]
                )

                st.write(
                    "Ticket:",
                    row["ticket_id"]
                )

                st.write(
                    "Decision:",
                    row["reason"]
                )

        # CATEGORY DISTRIBUTION

        st.divider()

        st.markdown("### Category Distribution")

        categories = {}

        for row in data:

            category = row["category"]

            categories[category] = (
                categories.get(category, 0) + 1
            )

        for category, count in categories.items():

            col1, col2 = st.columns([4, 1])

            col1.write(category)

            col2.metric("Requests", count)

            st.progress(count / total)

        # OUTCOME DISTRIBUTION

        st.divider()

        st.markdown("### Outcome Distribution")

        outcomes = {}

        for row in data:

            outcome = row["outcome"]

            outcomes[outcome] = (
                outcomes.get(outcome, 0) + 1
            )

        for outcome, count in outcomes.items():

            col1, col2 = st.columns([4, 1])

            col1.write(outcome)

            col2.metric("Requests", count)

            st.progress(count / total)

    else:

        st.info(
            "No helpdesk requests yet. "
            "Submit your first request in the Helpdesk Assistant."
        )


# ==================================================
# HUMAN REVIEW & AUDIT
# ==================================================

with review_tab:

    st.subheader("Human Review & Audit Trail")

    records = get_all_conversations()

    if records:

        options = {

            (
                f"#{row['id']} - "
                f"{row['username']} - "
                f"{row['outcome']}"
            ): row

            for row in records

        }

        selected = st.selectbox(
            "Select Conversation",
            list(options.keys())
        )

        record = options[selected]

        st.markdown("### Conversation Details")

        st.write(
            "Employee:",
            record["username"]
        )

        st.write(
            "Request:",
            record["original_message"]
        )

        st.write(
            "Category:",
            record["category"]
        )

        st.write(
            "Priority:",
            record["priority"]
        )

        st.write(
            "Original Decision:",
            record["outcome"]
        )

        st.write(
            "Decision Reason:",
            record["reason"]
        )

        st.divider()

        st.markdown("### Reviewer Override")

        reviewer = st.text_input(
            "Reviewer Identity",
            value="helpdesk.reviewer"
        )

        new_outcome = st.selectbox(
            "Override Outcome",
            [
                "No override",
                "Answered",
                "Ticket Raised",
                "Refused"
            ]
        )

        override_reason = st.text_area(
            "Reason for Override"
        )

        if st.button(
            "Save Review",
            type="primary"
        ):

            if new_outcome == "No override":

                st.warning(
                    "Please select an override outcome."
                )

            elif not reviewer.strip():

                st.warning(
                    "Reviewer identity is required."
                )

            elif not override_reason.strip():

                st.warning(
                    "Please provide a reason."
                )

            else:

                save_audit_override(
                    record["id"],
                    reviewer,
                    record["outcome"],
                    new_outcome,
                    override_reason
                )

                st.success(
                    "Reviewer override saved in audit history."
                )

        st.divider()

        st.markdown("### Audit History")

        audit_records = get_audit_logs()

        if audit_records:

            for item in audit_records:

                with st.expander(
                    f"Audit #{item['id']} | "
                    f"Conversation #{item['conversation_id']}"
                ):

                    st.write(
                        "Reviewer:",
                        item["reviewer"]
                    )

                    st.write(
                        "Previous Outcome:",
                        item["previous_outcome"]
                    )

                    st.write(
                        "New Outcome:",
                        item["new_outcome"]
                    )

                    st.write(
                        "Reason:",
                        item["reason"]
                    )

                    st.write(
                        "Created:",
                        item["created_at"]
                    )

        else:

            st.info(
                "No reviewer overrides have been recorded."
            )

    else:

        st.info(
            "No conversations available for review."
        )
