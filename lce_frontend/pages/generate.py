import streamlit as st

from lce_frontend.utils import APIClient


TONE_OPTIONS = ["formal", "firm", "conciliatory", "neutral", "urgent"]
JURISDICTION_SUGGESTIONS = [
    "",
    "US Federal",
    "California",
    "New York",
    "Delaware",
    "Texas",
    "EU/GDPR",
    "United Kingdom",
]


def render_form_field(field_name: str, field_info: dict, key_prefix: str) -> object:
    """Render a Streamlit form widget based on JSON Schema field info."""
    description = field_info.get("description", field_name.replace("_", " ").title())
    field_type = field_info.get("type", "string")
    widget_key = f"{key_prefix}_{field_name}"

    if field_type == "array":
        raw = st.text_area(
            description + " (one per line)",
            key=widget_key,
            height=100,
        )
        return [line.strip() for line in raw.split("\n") if line.strip()]

    if field_type == "integer":
        return st.number_input(
            description,
            min_value=field_info.get("minimum", 0),
            step=1,
            key=widget_key,
        )

    if field_info.get("format") == "date":
        import datetime

        val = st.date_input(description, key=widget_key)
        return val.isoformat() if val else None

    # String fields
    if "pattern" in field_info and "award|reject" in field_info["pattern"]:
        return st.selectbox(description, ["award", "reject"], key=widget_key)

    # Use text_area for likely long-form fields
    long_fields = {"description", "rationale", "instructions", "requirements", "matter", "reason"}
    if any(kw in field_name.lower() for kw in long_fields):
        return st.text_area(description, key=widget_key)

    return st.text_input(description, key=widget_key)


def render():
    st.header("Generate Communication")

    client = APIClient(st.session_state.get("api_url", "http://localhost:8000"))

    # Load available communication types
    try:
        templates = client.list_templates()
    except Exception as e:
        st.error(f"Cannot connect to API. Is the backend running? ({e})")
        return

    if not templates:
        st.warning("No communication types available.")
        return

    # Type selection
    type_options = {t["display_name"]: t["type_key"] for t in templates}
    selected_name = st.selectbox("Communication Type", list(type_options.keys()))
    selected_type = type_options[selected_name]

    # Description
    desc = next((t["description"] for t in templates if t["type_key"] == selected_type), "")
    st.caption(desc)

    # Load schema for selected type
    try:
        schema_resp = client.get_template_schema(selected_type)
    except Exception as e:
        st.error(f"Failed to load schema: {e}")
        return

    json_schema = schema_resp["json_schema"]
    properties = json_schema.get("properties", {})
    required_fields = json_schema.get("required", [])

    st.markdown("---")

    # Author field (common to all types)
    author = st.text_input("Author (your name)", key="author_field")

    # Dynamic form fields
    st.subheader("Communication Details")
    form_data = {}
    for field_name, field_info in properties.items():
        value = render_form_field(field_name, field_info, selected_type)
        form_data[field_name] = value

    # Claude enhancement (optional)
    st.markdown("---")
    api_key = st.session_state.get("anthropic_api_key", "")
    enhance_enabled = bool(api_key)

    if enhance_enabled:
        st.subheader("AI Enhancement (Optional)")
        use_enhancement = st.checkbox("Enhance with Claude before generating")

        if use_enhancement:
            col1, col2 = st.columns(2)
            with col1:
                tone = st.selectbox("Tone", ["(none)"] + TONE_OPTIONS, key="enhance_tone")
                tone = None if tone == "(none)" else tone
            with col2:
                jurisdiction = st.selectbox(
                    "Jurisdiction",
                    JURISDICTION_SUGGESTIONS,
                    key="enhance_jurisdiction",
                )
                jurisdiction = None if not jurisdiction else jurisdiction

            # Select which text fields to enhance
            text_fields = [
                k for k, v in form_data.items()
                if isinstance(v, str) and len(v) > 10
            ]
            if text_fields:
                fields_to_enhance = st.multiselect(
                    "Fields to enhance",
                    text_fields,
                    default=text_fields,
                    key="enhance_fields",
                )

                if st.button("Enhance Selected Fields"):
                    for field_name in fields_to_enhance:
                        with st.spinner(f"Enhancing {field_name}..."):
                            try:
                                enhanced = client.enhance_text(
                                    text=form_data[field_name],
                                    api_key=api_key,
                                    tone=tone,
                                    jurisdiction=jurisdiction,
                                )
                                form_data[field_name] = enhanced
                                st.success(f"Enhanced: {field_name}")
                                st.text_area(
                                    f"Enhanced {field_name}",
                                    value=enhanced,
                                    key=f"enhanced_{field_name}",
                                    disabled=True,
                                )
                            except Exception as e:
                                st.error(f"Enhancement failed for {field_name}: {e}")
            else:
                st.info("Enter text in the fields above before enhancing.")
    else:
        st.info(
            "To enable AI enhancement, add your Anthropic API key in Settings."
        )

    # Generate button
    st.markdown("---")
    if st.button("Generate Communication", type="primary"):
        if not author:
            st.error("Author name is required.")
            return

        # Validate required fields
        missing = []
        for field_name in required_fields:
            val = form_data.get(field_name)
            if val is None or val == "" or val == []:
                missing.append(field_name)
        if missing:
            st.error(f"Missing required fields: {', '.join(missing)}")
            return

        with st.spinner("Generating communication..."):
            try:
                result = client.generate_communication(
                    communication_type=selected_type,
                    fields=form_data,
                    author=author,
                )
                st.success("Communication generated successfully!")

                # Show result details
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Type:** {selected_name}")
                    st.write(f"**Recipient:** {result.get('recipient', 'N/A')}")
                with col2:
                    st.write(f"**Status:** {result['status']}")
                    st.write(f"**ID:** {result['id']}")

                # Download button
                comm_id = result["id"]
                try:
                    file_bytes, filename = client.download_communication(comm_id)
                    st.download_button(
                        label="Download .docx",
                        data=file_bytes,
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                except Exception as e:
                    st.error(f"Download failed: {e}")

            except Exception as e:
                st.error(f"Generation failed: {e}")
