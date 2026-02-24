import streamlit as st
import os
import zipfile
from io import BytesIO

# 1. SETUP
st.set_page_config(page_title="TidyUp Web", page_icon="🧹")
st.title("🧹 TidyUp Online")
st.write("Upload a mess of files, and I'll give you back an organized ZIP!")

# 2. THE MAP
EXTENSIONS = {
    'jpg': 'Images', 'png': 'Images', 'jpeg': 'Images',
    'pdf': 'Documents', 'docx': 'Documents', 'txt': 'Notes',
    'zip': 'Compressed', 'mp3': 'Music', 'mp4': 'Video'
}

# 3. UPLOAD INTERFACE
uploaded_files = st.file_uploader("Choose files to organize", accept_multiple_files=True)

if uploaded_files:
    if st.button("Organize & Download ZIP"):
        # Create a buffer to hold the ZIP in memory
        zip_buffer = BytesIO()
        
        with zipfile.ZipFile(zip_buffer, "w") as zip_file:
            for file in uploaded_files:
                # Get the extension
                ext = file.name.split('.')[-1].lower()
                folder = EXTENSIONS.get(ext, "Others")
                
                # Create a path inside the ZIP: Folder/Filename
                zip_path = f"{folder}/{file.name}"
                
                # Write the file into the ZIP
                zip_file.writestr(zip_path, file.getvalue())
        
        # Provide the download button
        st.success("✅ Files Organized!")
        st.download_button(
            label="📥 Download Organized ZIP",
            data=zip_buffer.getvalue(),
            file_name="tidyup_organized.zip",
            mime="application/zip"
        )
