"""
Automatic File Renamer - Streamlit Application
This application allows users to upload multiple files and rename them sequentially
while preserving their file extensions, then download the renamed files.
"""

import streamlit as st
import os
import io
import zipfile
from pathlib import Path

# Configure page settings
st.set_page_config(
    page_title="Automatic File Renamer",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTitle {
        color: #1f77b4;
        text-align: center;
    }
    .success-message {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .info-message {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []

if 'renamed_files' not in st.session_state:
    st.session_state.renamed_files = {}

if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False

# Title and description
st.title("📁 Automatic File Renamer")
st.markdown("""
This application allows you to:
- Upload multiple files at once
- Automatically rename them with sequential numbering
- Preserve original file formats and extensions
- Download individual renamed files or all files as a ZIP archive
""")

st.divider()

# Sidebar for instructions
with st.sidebar:
    st.header("📖 Instructions")
    st.markdown("""
    **Step 1:** Upload multiple files using the uploader
    
    **Step 2:** Configure the renaming options:
    - Set a custom prefix for your files
    - Choose the starting number (0 or 1)
    
    **Step 3:** Preview how files will be renamed
    
    **Step 4:** Click "Process and Rename Files"
    
    **Step 5:** Download renamed files:
    - Download individually, or
    - Download all as ZIP archive
    
    **File Format:** `prefix_001.ext`, `prefix_002.ext`, etc.
    """)

st.divider()

# Step 1: File Upload Section
st.header("Step 1: Upload Files")
col1, col2 = st.columns([2, 1])

with col1:
    uploaded_files = st.file_uploader(
        "Upload multiple files to rename",
        accept_multiple_files=True,
        key="file_uploader"
    )

if uploaded_files:
    st.session_state.uploaded_files = uploaded_files
    st.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully!")
    
    # Display uploaded file names
    with st.expander("📋 View Uploaded Files", expanded=True):
        for i, file in enumerate(uploaded_files, 1):
            st.text(f"{i}. {file.name}")

st.divider()

# Step 2: Configuration Section
st.header("Step 2: Configure Renaming Options")
col1, col2, col3 = st.columns(3)

with col1:
    prefix = st.text_input(
        "Enter file prefix",
        value="file",
        help="Prefix for renamed files (e.g., 'file' will create file_001, file_002, etc.)"
    )

with col2:
    start_number = st.radio(
        "Starting number",
        options=[1, 0],
        help="Choose whether to start numbering from 0 or 1"
    )

with col3:
    number_padding = st.select_slider(
        "Number padding (digits)",
        options=[2, 3, 4, 5],
        value=3,
        help="Number of digits for zero-padding (e.g., 001, 0001)"
    )

st.divider()

# Step 3: Preview Section
st.header("Step 3: Preview Renamed Files")

if st.session_state.uploaded_files:
    preview_data = []
    
    for i, file in enumerate(st.session_state.uploaded_files, start=start_number):
        # Get file extension
        file_extension = Path(file.name).suffix
        
        # Create new filename
        new_name = f"{prefix}_{i:0{number_padding}d}{file_extension}"
        
        preview_data.append({
            "Original Name": file.name,
            "New Name": new_name
        })
    
    # Display preview in a table format
    with st.expander("📋 Preview Renaming Results", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Original Names")
            for item in preview_data:
                st.text(item["Original Name"])
        
        with col2:
            st.subheader("New Names")
            for item in preview_data:
                st.text(item["New Name"])

st.divider()

# Step 4: Processing Section
st.header("Step 4: Process Files")

if st.button("🔄 Process and Rename Files", type="primary", use_container_width=True):
    if not st.session_state.uploaded_files:
        st.error("❌ Please upload files first!")
    elif not prefix or prefix.strip() == "":
        st.error("❌ Please enter a valid prefix!")
    else:
        # Process files
        with st.spinner("Processing files..."):
            st.session_state.renamed_files = {}
            
            for i, file in enumerate(st.session_state.uploaded_files, start=start_number):
                # Get file extension
                file_extension = Path(file.name).suffix
                
                # Create new filename
                new_name = f"{prefix}_{i:0{number_padding}d}{file_extension}"
                
                # Read file content
                file_content = file.read()
                
                # Store in session state
                st.session_state.renamed_files[new_name] = file_content
        
        st.session_state.processing_complete = True
        st.success(f"✅ Successfully processed {len(st.session_state.renamed_files)} file(s)!")

st.divider()

# Step 5: Download Section
st.header("Step 5: Download Renamed Files")

if st.session_state.processing_complete and st.session_state.renamed_files:
    st.info(f"📦 {len(st.session_state.renamed_files)} file(s) ready for download")
    
    # Display renamed files
    with st.expander("📋 View Renamed Files", expanded=True):
        for i, filename in enumerate(st.session_state.renamed_files.keys(), 1):
            st.text(f"{i}. {filename}")
    
    st.subheader("Download Options")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Individual Downloads**")
        for filename, file_content in st.session_state.renamed_files.items():
            st.download_button(
                label=f"📥 Download {filename}",
                data=file_content,
                file_name=filename,
                key=f"download_{filename}"
            )
    
    with col2:
        st.markdown("**Bulk Download**")
        
        # Create ZIP file in memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for filename, file_content in st.session_state.renamed_files.items():
                zip_file.writestr(filename, file_content)
        
        zip_buffer.seek(0)
        
        st.download_button(
            label="📦 Download All as ZIP",
            data=zip_buffer.getvalue(),
            file_name=f"{prefix}_files.zip",
            mime="application/zip",
            use_container_width=True
        )
    
    # Reset option
    st.divider()
    if st.button("🔄 Process Another Batch", use_container_width=True):
        st.session_state.uploaded_files = []
        st.session_state.renamed_files = {}
        st.session_state.processing_complete = False
        st.rerun()
else:
    if not st.session_state.processing_complete:
        st.info("👆 Upload files and click 'Process and Rename Files' to get started!")

st.divider()

# Footer
st.markdown("""
---
**Auto Renamer v1.0** | Made with Streamlit | Supports all file formats and extensions
""")
