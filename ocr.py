import streamlit as st
from PIL import Image
import pytesseract
import tempfile
import fitz
import os
import re
import spacy
import cv2
import numpy as np

nlp = spacy.load("en_core_web_sm")

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

st.title("OCR APPLICATION FOR TEXT EXTRACTION")

def preprocess_image(image):
    image_np = np.array(image)
    gray = cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    return Image.fromarray(thresh)

def clean_text(text):
    text = text.replace('\n', ' ').replace('\t', '')
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# Function to extract specific fields from text
def extract_fields(text):
    data = {
        "name": None,
        "phone": None,
        "email": None,
        "address": None
    }
    
    # Process with spaCy for entity recognition
    doc = nlp(text)
    
    # Extract entities
    for ent in doc.ents:
        if ent.label_ == "PERSON" and not data["name"]:
            data["name"] = ent.text
        elif ent.label_ in ["GPE", "LOC"] and not data["address"]:
            data["address"] = ent.text
    
    # Email regex pattern
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    email_match = re.search(email_pattern, text)
    if email_match:
        data["email"] = email_match.group(0)
    
    # Phone number regex pattern
    phone_pattern = r'\+?\d[\d\s().-]{8,}\d'
    phone_match = re.search(phone_pattern, text)
    if phone_match:
        data["phone"] = phone_match.group(0)
    
    return data

st.subheader("Upload Document")
upload_file = st.file_uploader("Upload an image or PDF file", type=['png','jpg','jpeg','pdf'])

if upload_file is not None:
    st.success("Document uploaded successfully! Processing...")
    
    if upload_file.type == "application/pdf":
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
            temp_pdf.write(upload_file.read())
            temp_pdf_path = temp_pdf.name
            
            pdf_doc = fitz.open(temp_pdf_path)
            text = ""

            with st.spinner("Extracting text from PDF..."):
                for page in pdf_doc:
                    page_text = page.get_text("text")
                    if not page_text.strip(): 
                        # If text extraction fails, use OCR
                        pix = page.get_pixmap()
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        page_text = pytesseract.image_to_string(img)
                    text += f"{page_text}\n"
            
            # Extract specific fields
            text = clean_text(text)
            extracted_data = extract_fields(text)
            
            # Display the extracted fields
            st.subheader("Extracted Data")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Document Text")
                st.text_area("Full Text", text, height=200)
            
            with col2:
                st.markdown("### Extracted Fields")
                st.text_input("Name", value=extracted_data["name"] or "Not found")
                st.text_input("Phone", value=extracted_data["phone"] or "Not found")
                st.text_input("Email", value=extracted_data["email"] or "Not found")
                st.text_input("Address", value=extracted_data["address"] or "Not found")
            
            # Clean up the temp file
            try:
                os.unlink(temp_pdf_path)
            except:
                pass
    else:
        image = Image.open(upload_file)
        
        # Preprocess the image for better OCR results
        processed_image = preprocess_image(image)
        
        with st.spinner("Extracting text from image..."):
            text = pytesseract.image_to_string(processed_image)
        
        # Extract specific fields
        text = clean_text(text)
        extracted_data = extract_fields(text)
        
        # Display the results
        st.subheader("Extracted Data")
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Document Text")
            st.text_area("Full Text", text, height=200)
        
        with col2:
            st.markdown("### Extracted Fields")
            st.text_input("Name", value=extracted_data["name"] or "Not found")
            st.text_input("Phone", value=extracted_data["phone"] or "Not found")
            st.text_input("Email", value=extracted_data["email"] or "Not found")
            st.text_input("Address", value=extracted_data["address"] or "Not found")
