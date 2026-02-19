import streamlit as st
import segno
from segno import helpers
import numpy as np
from PIL import Image
import io
from pyzbar.pyzbar import decode
import imageio

st.set_page_config(page_title="QR Made Easy", layout="wide")

# Function to add a logo to the QR code
def add_logo(qr_image, logo):
    qr_img = qr_image.convert("RGBA")
    logo_img = Image.open(logo).convert("RGBA")
    
    # Resize logo to 20% of QR code size
    qr_size = qr_img.size[0]
    logo_size = qr_size // 5
    logo_img = logo_img.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
    
    # Center the logo
    pos = ((qr_size - logo_size) // 2, (qr_size - logo_size) // 2)
    qr_img.paste(logo_img, pos, logo_img)
    return qr_img

# Function to crop QR code to its content
def crop_qr(image, bg_color="#FFFFFF"):
    img_array = np.array(image.convert("RGB"))
    bg_color = tuple(int(bg_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    
    # Find non-background pixels
    non_bg = np.any(img_array != bg_color, axis=2)
    rows, cols = np.where(non_bg)
    
    if len(rows) == 0 or len(cols) == 0:
        return image
    
    # Crop to bounding box
    top, bottom = rows.min(), rows.max()
    left, right = cols.min(), cols.max()
    return image.crop((left, top, right + 1, bottom + 1))
    
st.title("QR :red[Made] Easy")
st.header("Generate:red[.] Scan:red[.] Customize:red[.]")
st.write(":gray[Welcome to QR Made Easy, the all-in-one platform to create, scan, and customize QR codes effortlessly. Whether you're promoting a brand, sharing a link, or designing for print, our easy-to-use tools let you style your QR codes with colors, logos and backgrounds. Choose from multiple formats and bring creativity to every code. Explore this world of dynamic QR Codes.]")
# Tabs for generator and scanner
tab1, tab2 = st.tabs(["Generate QR", "Scan QR"])

with tab1:
    st.header("Generate Your QR Code")
    
    # Input for QR code data
    qr_data = st.text_input("Enter Text or URL", placeholder="https://example.com")
    
    # Color and scale options
    col1, col2 = st.columns(2)
    with col1:
        fg_color = st.color_picker("QR Color", "#000000")
        bg_color = st.color_picker("Background Color", "#FFFFFF")
    with col2:
        scale = st.slider("Size", 1, 10, 5)
    
    # Style and logo options
    logo_file = st.file_uploader("Add Logo (PNG/JPG)", type=["png", "jpg", "jpeg"])
    
    # Animation and format options
    # `animate = st.checkbox("Make Animated QR Code (GIF)")
    file_format = st.selectbox("Download As", ["PNG", "JPG", "JPEG", "SVG"])
    
    if st.button("Generate"):
        if not qr_data:
            st.error("Please enter Text or URL.")
        else:
            # Create QR code
            qr = segno.make(qr_data)
            buffer = io.BytesIO()
            
            if file_format in ["PNG", "JPG", "JPEG"]:
                qr.save(buffer, kind="png", scale=scale, dark=fg_color, quiet_zone=bg_color)
                qr_image = Image.open(buffer).convert("RGBA")
                
                # Add logo if uploaded
                if logo_file:
                    qr_image = add_logo(qr_image, logo_file)
                
                # Crop QR code
                qr_image = crop_qr(qr_image, bg_color)
                
                # Save in chosen format
                buffer = io.BytesIO()
                if file_format == "PNG":
                    qr_image.save(buffer, format="PNG")
                    mime = "image/png"
                    file_ext = "png"
                else:  # JPG or JPEG
                    qr_image.convert("RGB").save(buffer, format="JPEG", quality=95)
                    mime = "image/jpeg"
                    file_ext = "jpg" if file_format == "JPG" else "jpeg"
                
                # Show and download
                st.image(qr_image, caption="Your QR Code")
                st.download_button(
                        label=f"Download {file_format}",
                        data=buffer.getvalue(),
                        file_name=f"qr_code.{file_ext}",
                        mime=mime
                    )
                            
            elif file_format == "SVG":
                qr.save(buffer, kind="svg", scale=scale, dark=fg_color, quiet_zone=bg_color)
                st.download_button(
                    label="Download SVG",
                    data=buffer.getvalue(),
                    file_name="qr_code.svg",
                    mime="image/svg+xml"
                )

with tab2:
    st.header("Scan a QR Code")
    
    image_file = st.file_uploader("Upload QR Code Image", type=["png", "jpg", "jpeg"])
    if image_file:
        image = Image.open(image_file)
        img_array = np.array(image)
        
        # Decode QR code
        decoded = decode(img_array)
        if decoded:
            for obj in decoded:
                st.write(f"**Hidden Message**: {obj.data.decode('utf-8')}")
            st.image(image, caption="Uploaded QR Code")
        else:
            st.error("No QR code found! Please upload a valid QR image.")