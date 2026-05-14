import streamlit as st
import pandas as pd
from streamlit_gps_location import gps_location_button
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from datetime import date
from io import BytesIO
from PIL import Image
import textwrap

st.set_page_config(page_title="Field Report", layout="centered")
st.title("Field Report App")
st.write("Record an observation, location, photo and generate a PDF report.")

# 1. User information
st.header("1. User information")
researcher = st.text_input("Researcher name")
title = st.text_input("Discovery title")
notes = st.text_area("Description / notes")

# 2. GPS location
st.header("2. GPS location")
location = gps_location_button(buttonText="Get my location")
lat = lon = None

if location and location.get("latitude") is not None and location.get("longitude") is not None:
    lat = location["latitude"]
    lon = location["longitude"]
    st.write(f"Latitude: {lat}")
    st.write(f"Longitude: {lon}")
    st.map(pd.DataFrame({"lat": [lat], "lon": [lon]}))
else:
    st.info("Press the button and allow location permissions.")

# 3. Visual evidence
st.header("3. Visual evidence")
photo = st.camera_input("Take a photo")
if photo:
    st.image(photo, caption="Evidence photo")

# 4. PDF generation
st.header("4. PDF report")

def create_pdf(researcher, title, notes, lat, lon, photo):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    left_margin = 50
    right_margin = 50
    bottom_margin = 50
    y = height - 60

    def new_page_if_needed(required_space):
        nonlocal y
        if y - required_space < bottom_margin:
            pdf.showPage()
            y = height - 60

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawCentredString(width / 2, y, "FIELD REPORT")

    y -= 50
    pdf.setFont("Helvetica", 11)
    pdf.drawString(left_margin, y, f"Researcher: {researcher}")
    pdf.drawString(380, y, f"Date: {date.today()}")

    y -= 30
    pdf.drawString(left_margin, y, f"Title: {title}")

    y -= 20
    pdf.drawString(left_margin, y, f"Coordinates: {lat}, {lon}")

    y -= 35
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(left_margin, y, "Description / notes:")

    y -= 18
    pdf.setFont("Helvetica", 11)

    # Wrap long lines so they do not run into the image
    wrapped_lines = []
    for paragraph in notes.split("\n"):
        if paragraph.strip() == "":
            wrapped_lines.append("")
        else:
            wrapped_lines.extend(textwrap.wrap(paragraph, width=85))

    for line in wrapped_lines:
        new_page_if_needed(15)
        pdf.drawString(left_margin, y, line)
        y -= 15

    if photo:
        # Leave clear space after the observations
        y -= 25
        new_page_if_needed(250)

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(left_margin, y, "Evidence photo:")
        y -= 215

        image = Image.open(photo)
        image.thumbnail((300, 200))
        img_buffer = BytesIO()
        image.save(img_buffer, format="PNG")
        img_buffer.seek(0)

        pdf.drawImage(
            ImageReader(img_buffer),
            left_margin,
            y,
            width=300,
            height=200,
            preserveAspectRatio=True,
            anchor="sw"
        )

    pdf.save()
    buffer.seek(0)
    return buffer

missing = []
if not researcher:
    missing.append("researcher name")
if not title:
    missing.append("discovery title")
if not notes:
    missing.append("description / notes")
if lat is None or lon is None:
    missing.append("GPS location")
if photo is None:
    missing.append("photo")

if missing:
    st.warning("Complete before generating the report: " + ", ".join(missing))
else:
    pdf_file = create_pdf(researcher, title, notes, lat, lon, photo)
    st.download_button(
        "Download PDF report",
        data=pdf_file,
        file_name="field_report.pdf",
        mime="application/pdf",
        use_container_width=True
    )
