from datetime import date
from io import BytesIO
import tempfile

import pandas as pd
import streamlit as st
from fpdf import FPDF
from streamlit_gps_location import gps_location_button


st.set_page_config(
    page_title="Field Scientific Report",
    page_icon="🔎",
    layout="centered"
)

st.markdown(
    """
    <style>
    .main .block-container {max-width: 680px; padding-top: 1.2rem;}
    div.stButton > button, div.stDownloadButton > button {width: 100%; border-radius: 12px;}
    .small-note {font-size: 0.9rem; color: #666;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🔎 Field Scientific Report")
st.caption("Mobile-style app to document a real-world scientific observation.")


def clean_text(text: str) -> str:
    """Avoid PDF encoding problems with special characters."""
    replacements = {
        "’": "'", "‘": "'", "“": '"', "”": '"',
        "–": "-", "—": "-", "…": "..."
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def build_pdf(researcher, title, notes, latitude, longitude, image_file):
    pdf = FPDF()
    pdf.add_page()

    # Header
    pdf.set_fill_color(38, 125, 50)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 18, "FIELD REPORT", ln=True, align="C", fill=True)

    pdf.ln(10)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(35, 8, "Researcher:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(90, 8, clean_text(researcher), 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(18, 8, "Date:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, date.today().strftime("%d/%m/%Y"), ln=True)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(35, 8, "Coordinates:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Lat: {latitude:.6f}, Lon: {longitude:.6f}", ln=True)

    pdf.ln(4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    pdf.set_font("Arial", "B", 12)
    pdf.multi_cell(0, 7, "Finding: " + clean_text(title))
    pdf.ln(2)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Observation notes:", ln=True)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 6, clean_text(notes))

    pdf.ln(6)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Visual evidence:", ln=True)

    # Save photo temporarily because FPDF needs a path
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(image_file.getvalue())
        tmp_path = tmp.name

    current_y = pdf.get_y() + 2
    pdf.image(tmp_path, x=20, y=current_y, w=90)

    return bytes(pdf.output(dest="S"))


st.header("1. User information")
researcher = st.text_input("Researcher name")
discovery_title = st.text_input("Title of the discovery")
notes = st.text_area("Description / notes", height=130)

st.header("2. GPS location")
st.markdown('<p class="small-note">On mobile, allow location permissions when the browser asks.</p>', unsafe_allow_html=True)
location_data = gps_location_button(buttonText="📍 Capture GPS location")

latitude = None
longitude = None

if location_data:
    latitude = location_data.get("latitude")
    longitude = location_data.get("longitude")

    if latitude is not None and longitude is not None:
        st.success(f"Location captured: {latitude:.6f}, {longitude:.6f}")
        map_data = pd.DataFrame({"lat": [latitude], "lon": [longitude]})
        st.map(map_data)
    else:
        st.warning("Location was requested, but valid coordinates were not received.")
else:
    st.info("Press the button above to capture your location.")

st.header("3. Visual evidence")
photo = st.camera_input("Take a photo as evidence")

if photo is not None:
    st.image(photo, caption="Photo captured", use_container_width=True)

st.header("4. PDF report")
required_missing = []
if not researcher.strip():
    required_missing.append("researcher name")
if not discovery_title.strip():
    required_missing.append("title of the discovery")
if not notes.strip():
    required_missing.append("description / notes")
if latitude is None or longitude is None:
    required_missing.append("GPS coordinates")
if photo is None:
    required_missing.append("photo evidence")

if required_missing:
    st.warning("Complete these fields before generating the report: " + ", ".join(required_missing) + ".")
else:
    try:
        pdf_bytes = build_pdf(researcher, discovery_title, notes, latitude, longitude, photo)
        st.download_button(
            label="⬇️ Download PDF report",
            data=pdf_bytes,
            file_name="field_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
        st.success("Report ready.")
    except Exception as error:
        st.error("The PDF could not be generated. Check the photo and try again.")
        st.exception(error)
