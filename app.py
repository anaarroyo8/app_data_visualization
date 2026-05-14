import streamlit as st
import pandas as pd
from streamlit_gps_location import gps_location_button
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from datetime import date
import tempfile

st.set_page_config(page_title="Field Report App", layout="centered")

st.title("Field Report App")
st.write("Record a discovery, capture location, take a photo, and download a PDF report.")

# 1. User information
st.header("1. User Information")
researcher = st.text_input("Researcher name")
title = st.text_input("Title of the discovery")
notes = st.text_area("Description / notes")

# 2. GPS Location
st.header("2. GPS Location")
location = gps_location_button(buttonText="Get my location")
lat = None
lon = None

if location:
    lat = location.get("latitude")
    lon = location.get("longitude")

    if lat is not None and lon is not None:
        st.success(f"Location captured: {lat}, {lon}")
        st.map(pd.DataFrame({"lat": [lat], "lon": [lon]}))
    else:
        st.warning("Location was not captured correctly. Try again.")
else:
    st.info("Press the button to capture your GPS location.")

# 3. Visual evidence
st.header("3. Visual Evidence")
photo = st.camera_input("Take a photo")

# PDF function

def create_pdf(researcher, title, notes, lat, lon, photo):
    temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    c = canvas.Canvas(temp_pdf.name, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 60, "FIELD REPORT")

    c.setFont("Helvetica", 11)
    y = height - 110
    c.drawString(50, y, f"Researcher: {researcher}")
    c.drawString(380, y, f"Date: {date.today()}")

    y -= 30
    c.drawString(50, y, f"Coordinates: {lat}, {lon}")

    y -= 40
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, f"Finding: {title}")

    y -= 25
    c.setFont("Helvetica", 11)
    c.drawString(50, y, "Observations:")
    y -= 18

    text = c.beginText(50, y)
    text.setFont("Helvetica", 10)
    for line in notes.split("\n"):
        text.textLine(line[:90])
    c.drawText(text)

    if photo is not None:
        image = ImageReader(photo)
        c.drawImage(image, 50, 210, width=250, preserveAspectRatio=True, mask="auto")

    c.save()
    return temp_pdf.name

# 4. PDF generation
st.header("4. PDF Report")

if st.button("Generate PDF", use_container_width=True):
    missing = []
    if not researcher:
        missing.append("researcher name")
    if not title:
        missing.append("title of the discovery")
    if not notes:
        missing.append("description / notes")
    if lat is None or lon is None:
        missing.append("GPS location")
    if photo is None:
        missing.append("photo")

    if missing:
        st.error("Please complete: " + ", ".join(missing))
    else:
        pdf_path = create_pdf(researcher, title, notes, lat, lon, photo)
        with open(pdf_path, "rb") as f:
            st.download_button(
                "Download PDF report",
                data=f,
                file_name="field_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
