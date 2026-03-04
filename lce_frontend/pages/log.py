import streamlit as st

from lce_frontend.utils import APIClient

COMM_TYPE_OPTIONS = [
    "",
    "breach_cure_notice",
    "privacy_incident_notification",
    "contract_award_rejection",
    "vendor_termination",
    "legal_hold_notice",
    "regulatory_inquiry_response",
    "board_executive_update",
]

STATUS_OPTIONS = ["", "draft", "sent", "final"]


def render():
    st.header("Communication Log")

    client = APIClient(st.session_state.get("api_url", "http://localhost:8000"))

    # Filters
    with st.expander("Filters", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            comm_type = st.selectbox(
                "Communication Type",
                COMM_TYPE_OPTIONS,
                format_func=lambda x: x.replace("_", " ").title() if x else "All Types",
                key="log_filter_type",
            )
        with col2:
            status = st.selectbox("Status", STATUS_OPTIONS, key="log_filter_status")
        with col3:
            author = st.text_input("Author", key="log_filter_author")

        col4, col5 = st.columns(2)
        with col4:
            date_from = st.date_input("From Date", value=None, key="log_filter_date_from")
        with col5:
            date_to = st.date_input("To Date", value=None, key="log_filter_date_to")

        search = st.text_input(
            "Search (recipient or summary)", key="log_filter_search"
        )

    # Build filter params
    filters = {}
    if comm_type:
        filters["communication_type"] = comm_type
    if status:
        filters["status"] = status
    if author:
        filters["author"] = author
    if date_from:
        filters["date_from"] = date_from.isoformat()
    if date_to:
        filters["date_to"] = date_to.isoformat()
    if search:
        filters["search"] = search

    # Pagination
    page_size = 20
    if "log_page" not in st.session_state:
        st.session_state.log_page = 0

    filters["skip"] = st.session_state.log_page * page_size
    filters["limit"] = page_size

    # Fetch data
    try:
        data = client.list_communications(**filters)
    except Exception as e:
        st.error(f"Cannot connect to API. Is the backend running? ({e})")
        return

    total = data["total"]
    items = data["items"]

    st.write(f"**{total} communication(s) found**")

    if not items:
        st.info("No communications match the current filters.")
        return

    # Display as table
    for item in items:
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1, 1])
            with col1:
                display_type = item["communication_type"].replace("_", " ").title()
                st.write(f"**{display_type}**")
            with col2:
                st.write(item.get("recipient") or "N/A")
            with col3:
                st.write(item["author"])
            with col4:
                created = item["created_at"][:10]
                st.write(created)
            with col5:
                current_status = item["status"]
                new_status = st.selectbox(
                    "Status",
                    STATUS_OPTIONS[1:],  # exclude empty
                    index=STATUS_OPTIONS[1:].index(current_status),
                    key=f"status_{item['id']}",
                    label_visibility="collapsed",
                )
                if new_status != current_status:
                    try:
                        client.update_status(item["id"], new_status)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Status update failed: {e}")

            # Download button
            try:
                file_bytes, filename = client.download_communication(item["id"])
                st.download_button(
                    label="Download",
                    data=file_bytes,
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    key=f"dl_{item['id']}",
                )
            except Exception:
                st.write("File unavailable")

            st.markdown("---")

    # Pagination controls
    total_pages = max(1, (total + page_size - 1) // page_size)
    current_page = st.session_state.log_page + 1

    col_prev, col_info, col_next = st.columns([1, 2, 1])
    with col_info:
        st.write(f"Page {current_page} of {total_pages}")
    with col_prev:
        if st.button("Previous", disabled=st.session_state.log_page == 0):
            st.session_state.log_page -= 1
            st.rerun()
    with col_next:
        if st.button("Next", disabled=current_page >= total_pages):
            st.session_state.log_page += 1
            st.rerun()
