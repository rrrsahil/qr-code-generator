"""Streamlit web application UI for the QR Code Generator."""

from __future__ import annotations

import logging

import streamlit as st

from main import (
    ERROR_CORRECTION_LEVELS,
    SUPPORTED_FORMATS,
    generate_qr_code,
    validate_qr_input,
)

logger = logging.getLogger(__name__)

QR_FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'%3E"
    "%3Crect width='24' height='24' rx='5' fill='%231A56DB'/%3E"
    "%3Crect x='4' y='4' width='6' height='6' rx='1' stroke='white' stroke-width='1.8'/%3E"
    "%3Crect x='6.2' y='6.2' width='1.6' height='1.6' fill='white'/%3E"
    "%3Crect x='14' y='4' width='6' height='6' rx='1' stroke='white' stroke-width='1.8'/%3E"
    "%3Crect x='16.2' y='6.2' width='1.6' height='1.6' fill='white'/%3E"
    "%3Crect x='4' y='14' width='6' height='6' rx='1' stroke='white' stroke-width='1.8'/%3E"
    "%3Crect x='6.2' y='16.2' width='1.6' height='1.6' fill='white'/%3E"
    "%3Crect x='14' y='14' width='2.2' height='2.2' fill='white'/%3E"
    "%3Crect x='17.8' y='14' width='2.2' height='2.2' fill='white'/%3E"
    "%3Crect x='14' y='17.8' width='2.2' height='2.2' fill='white'/%3E"
    "%3Crect x='17.8' y='17.8' width='2.2' height='2.2' fill='white'/%3E"
    "%3C/svg%3E"
)

st.set_page_config(
    page_title="QR Code Generator",
    page_icon=QR_FAVICON_DATA_URI,
    layout="wide",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stAppDeployButton"],
    .stDeployButton {
        display: none !important;
    }
    #MainMenu, footer {
        visibility: hidden;
    }
    .stApp {
        background-color: #EFF4FB;
        color: #111827;
    }
    .block-container {
        max-width: 1160px;
        padding: 0.75rem 1.5rem 1.5rem 1.5rem;
    }

    /* Header */
    .qr-header {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1rem 1.4rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .qr-header-left {
        display: flex;
        align-items: center;
        gap: 0.9rem;
    }
    .qr-logo-box {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        background-color: #EEF4FF;
        border: 1px solid #DBEAFE;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .qr-title {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0F172A !important;
        margin: 0;
        line-height: 1.15;
        letter-spacing: -0.02em;
    }
    .qr-title span {
        color: #1A56DB !important;
    }
    .qr-subtitle {
        font-size: 0.92rem;
        color: #475569;
        margin: 0.2rem 0 0 0;
    }
    .qr-badge {
        background-color: #EEF2FF;
        border: 1px solid #DBEAFE;
        border-radius: 999px;
        padding: 0.4rem 0.95rem;
        font-size: 0.83rem;
        font-weight: 600;
        color: #1E293B;
        white-space: nowrap;
    }

    /* White Cards for Streamlit bordered containers */
    [data-testid="stVerticalBlockBorderWrapper"],
    div[data-testid="stVerticalBlock"] > div[style*="border"] {
        background-color: #FFFFFF !important;
        border-radius: 14px !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04) !important;
        padding: 0.25rem 0.25rem 0.55rem 0.25rem !important;
    }

    /* Section Headings */
    .section-heading {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.25rem;
    }
    .step-pill {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background-color: #1A56DB;
        color: #FFFFFF;
        font-size: 0.82rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .section-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }
    .section-desc {
        font-size: 0.86rem;
        color: #64748B;
        margin: 0 0 0.7rem 2.25rem;
    }

    /* Validation Banners */
    .status-banner {
        border-radius: 8px;
        padding: 0.55rem 0.85rem;
        font-size: 0.87rem;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin: 0.35rem 0 0.5rem 0;
        box-sizing: border-box;
        width: 100%;
    }
    .status-valid {
        background-color: #E6F7ED;
        border: 1px solid #BBF7D0;
        color: #166534;
    }
    .status-invalid {
        background-color: #FEF2F2;
        border: 1px solid #FECACA;
        color: #991B1B;
    }
    .status-info {
        background-color: #F1F5F9;
        border: 1px solid #E2E8F0;
        color: #475569;
    }

    /* Clean Inputs & Color Pickers */
    div[data-testid="stTextInput"] input {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        color: #0F172A;
    }
    div[data-testid="stSelectbox"] > div > div {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        color: #0F172A;
    }
/* Clean Inputs */

    /* Primary Button */
    div.stButton > button[kind="primary"] {
        background-color: #1A56DB;
        border-color: #1A56DB;
        color: #FFFFFF;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.95rem;
        padding: 0.6rem 1rem;
        margin-top: 0.35rem;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #1E40AF;
        border-color: #1E40AF;
    }

    /* Preview Panel */
    .preview-banner-success {
        background-color: #EBF9F1;
        border: 1px solid #BBF7D0;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .preview-check-circle {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background-color: #16A34A;
        color: #FFFFFF;
        font-size: 1rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .preview-banner-title {
        color: #15803D;
        font-weight: 700;
        font-size: 1.02rem;
        margin: 0;
    }
    .preview-banner-sub {
        color: #166534;
        font-size: 0.85rem;
        margin: 0.1rem 0 0 0;
    }
    .meta-bar {
        background-color: #F1F5F9;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.6rem 0.9rem;
        font-size: 0.84rem;
        color: #334155;
        display: flex;
        justify-content: space-around;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 1rem 0;
    }
    .empty-preview {
        border: 2px dashed #CBD5E1;
        border-radius: 12px;
        padding: 3.5rem 1.25rem;
        margin: 0.25rem 0.25rem 0.5rem 0.25rem;
        box-sizing: border-box;
        text-align: center;
        color: #64748B;
        background-color: #F8FAFC;
    }

    /* Download Button */
    div.stDownloadButton > button {
        background-color: #16A34A;
        color: #FFFFFF;
        border-color: #16A34A;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.95rem;
        padding: 0.6rem 1rem;
    }
    div.stDownloadButton > button:hover {
        background-color: #15803D;
        border-color: #15803D;
        color: #FFFFFF;
    }

    /* Footer */
    .qr-footer {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.75rem 1.2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-top: 1.25rem;
        font-size: 0.85rem;
        color: #334155;
    }
    .qr-footer-right {
        font-style: italic;
        color: #475569;
    }
</style>
"""

QR_LOGO_SVG = (
    '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="3" y="3" width="7" height="7" rx="1.2" stroke="#1A56DB" stroke-width="2"/>'
    '<rect x="5.5" y="5.5" width="2" height="2" fill="#1A56DB"/>'
    '<rect x="14" y="3" width="7" height="7" rx="1.2" stroke="#1A56DB" stroke-width="2"/>'
    '<rect x="16.5" y="5.5" width="2" height="2" fill="#1A56DB"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1.2" stroke="#1A56DB" stroke-width="2"/>'
    '<rect x="5.5" y="16.5" width="2" height="2" fill="#1A56DB"/>'
    '<rect x="14" y="14" width="2.5" height="2.5" fill="#1A56DB"/>'
    '<rect x="18.5" y="14" width="2.5" height="2.5" fill="#1A56DB"/>'
    '<rect x="14" y="18.5" width="2.5" height="2.5" fill="#1A56DB"/>'
    '<rect x="18.5" y="18.5" width="2.5" height="2.5" fill="#1A56DB"/>'
    '</svg>'
)

BOX_SIZE_OPTIONS = {
    "Small (6)": 6,
    "Standard (10)": 10,
    "Large (14)": 14,
    "Extra Large (18)": 18,
}

BORDER_OPTIONS = {f"{n} module{'s' if n != 1 else ''}": n for n in range(1, 11)}

ERROR_CORRECTION_LABELS = {
    "L": "L (7%)",
    "M": "M (Recommended)",
    "Q": "Q (25%)",
    "H": "H (30%)",
}


def init_session_state() -> None:
    """Initialize Streamlit session state keys."""
    if "qr_result" not in st.session_state:
        st.session_state.qr_result = None
    if "qr_error" not in st.session_state:
        st.session_state.qr_error = None


def render_header() -> None:
    """Render the application header."""
    st.markdown(
        f"""
        <div class="qr-header">
            <div class="qr-header-left">
                <div class="qr-logo-box">{QR_LOGO_SVG}</div>
                <div>
                    <div class="qr-title">QR Code <span>Generator</span></div>
                    <div class="qr-subtitle">Create your QR codes instantly — for URLs, text and more!</div>
                </div>
            </div>
            <div class="qr-badge">⚡ Fast • Simple • Free</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the application footer."""
    st.markdown(
        """
        <div class="qr-footer">
            <div>💡 <strong>Quick Tips:</strong> You can scan this QR code with any smartphone or QR code scanner app.</div>
            <div class="qr-footer-right">
                Made with ❤️ by <strong>Alok Pandit</strong>
                (<a href="https://github.com/rrrsahil" target="_blank" style="color: #1A56DB; text-decoration: none;">@rrrsahil</a>)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Render the Streamlit QR Code Generator interface."""
    init_session_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    render_header()

    left_col, right_col = st.columns([1.05, 0.95], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown(
                """
                <div class="section-heading">
                    <span class="step-pill">1</span>
                    <div class="section-title">QR Code Input</div>
                </div>
                <div class="section-desc">Enter a URL or text to generate a QR code</div>
                """,
                unsafe_allow_html=True,
            )

            qr_input = st.text_input(
                label="URL or Text",
                placeholder="https://github.com/alokpandit",
                label_visibility="collapsed",
                key="qr_data_input",
            )

            is_valid_input, _, validation_message = validate_qr_input(qr_input)
            if qr_input.strip():
                if is_valid_input:
                    st.markdown(
                        f'<div class="status-banner status-valid">✅ <span>{validation_message}</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="status-banner status-invalid">⚠️ <span>{validation_message}</span></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    '<div class="status-banner status-info">ℹ️ <span>Enter an HTTP/HTTPS URL or any plain text above.</span></div>',
                    unsafe_allow_html=True,
                )

        st.write("")

        with st.container(border=True):
            st.markdown(
                """
                <div class="section-heading">
                    <span class="step-pill">2</span>
                    <div class="section-title">Customization Options</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            row1_col1, row1_col2, row1_col3 = st.columns(3)
            with row1_col1:
                fill_color = st.color_picker("Foreground Color", value="#000000")
            with row1_col2:
                back_color = st.color_picker("Background Color", value="#FFFFFF")
            with row1_col3:
                size_label = st.selectbox(
                    "Box Size",
                    options=list(BOX_SIZE_OPTIONS.keys()),
                    index=1,
                )
                box_size = BOX_SIZE_OPTIONS[size_label]

            row2_col1, row2_col2, row2_col3 = st.columns(3)
            with row2_col1:
                border_label = st.selectbox(
                    "Border Size",
                    options=list(BORDER_OPTIONS.keys()),
                    index=3,
                )
                border_size = BORDER_OPTIONS[border_label]
            with row2_col2:
                ec_selected = st.selectbox(
                    "Error Correction",
                    options=list(ERROR_CORRECTION_LEVELS.keys()),
                    index=1,
                    format_func=lambda code: ERROR_CORRECTION_LABELS[code],
                )
            with row2_col3:
                selected_format = st.selectbox(
                    "Image Format",
                    options=[fmt.upper() for fmt in SUPPORTED_FORMATS],
                    index=0,
                )

            output_filename = st.text_input(
                "Output Filename",
                value="my_qr_code",
                placeholder="my_qr_code",
            )

            generate_clicked = st.button(
                "Generate QR Code",
                type="primary",
                width="stretch",
            )

            if generate_clicked:
                if not is_valid_input:
                    st.session_state.qr_error = validation_message
                else:
                    try:
                        result = generate_qr_code(
                            data=qr_input,
                            filename=output_filename,
                            file_format=selected_format.lower(),
                            fill_color=fill_color,
                            back_color=back_color,
                            box_size=box_size,
                            border=border_size,
                            error_correction=ec_selected,
                            save_to_disk=True,
                        )
                        st.session_state.qr_result = result
                        st.session_state.qr_error = None
                    except ValueError as exc:
                        st.session_state.qr_error = str(exc)
                    except OSError as exc:
                        logger.exception("Failed to save QR code: %s", exc)
                        st.session_state.qr_error = (
                            "Unable to save the generated QR code. Please check filename and try again."
                        )

            if st.session_state.qr_error:
                st.error(st.session_state.qr_error, icon="⚠️")

    with right_col:
        with st.container(border=True):
            result = st.session_state.qr_result
            if result is not None:
                st.markdown(
                    """
                    <div class="preview-banner-success">
                        <span class="preview-check-circle">✓</span>
                        <div>
                            <div class="preview-banner-title">QR Code Generated Successfully!</div>
                            <div class="preview-banner-sub">Your QR code is ready to download.</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                _, img_col, _ = st.columns([1, 3, 1])
                with img_col:
                    st.image(result["image_bytes"], width="stretch")

                st.markdown(
                    f"""
                    <div class="meta-bar">
                        <span>📄 <strong>File:</strong> {result['filename']}</span>
                        <span>🖼️ <strong>Format:</strong> {result['format']}</span>
                        <span>📐 <strong>Size:</strong> {result['width']} × {result['height']} px</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.download_button(
                    label="⬇️ Download QR Code",
                    data=result["image_bytes"],
                    file_name=result["filename"],
                    mime=result["mime_type"],
                    width="stretch",
                )
            else:
                empty_html = (
                    '<div class="empty-preview">'
                    '<div style="display:inline-flex;align-items:center;justify-content:center;'
                    'width:56px;height:56px;border-radius:14px;background:#EEF4FF;'
                    f'border:1px solid #DBEAFE;margin-bottom:0.75rem;">{QR_LOGO_SVG}</div>'
                    '<div style="font-size:1.1rem;font-weight:700;color:#1E293B;margin-bottom:0.4rem;">'
                    'QR Code Preview</div>'
                    '<div style="font-size:0.92rem;">'
                    'Enter a URL or text on the left, customize your options, and click '
                    '<strong>Generate QR Code</strong> to see your preview here.'
                    '</div></div>'
                )
                st.markdown(empty_html, unsafe_allow_html=True)

    render_footer()


if __name__ == "__main__":
    main()
