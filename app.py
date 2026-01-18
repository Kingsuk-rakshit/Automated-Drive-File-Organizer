import streamlit as st
from core import organize_google_drive

# Streamlit Page Config

st.set_page_config(
    page_title="AI-Powered Google Drive Organizer",
    layout="centered"
)

# Header

st.title("AI-Powered Google Drive Organizer")

st.write(
    """
    This system automatically organizes files in **Google Drive** by
    understanding their **content and context** using an **AI language model**.
    
    It analyzes file metadata and extracted text (for supported file types),
    classifies each file, and moves it into the appropriate category folder.
    """
)

st.markdown("---")


# How It Works

st.subheader("How the System Works")

st.markdown(
    """
    1. Files are scanned from a **scoped Google Drive folder**  
    2. File metadata (name, type) and **text content** (PDF, DOCX, TXT, CSV, XLSX, MP4) are extracted  
    3. An **AI model (Groq LLM)** classifies each file by context  
    4. A **confidence score** determines whether files are auto-organized  
    5. Low-confidence or non-text files are sent to **Needs_Review**
    """
)

st.info(
    "📁 The system operates inside a dedicated folder: **AI_Drive_Organizer_Test**"
)

st.markdown("---")


# Run Organizer Button

if st.button("Run AI Organizer"):
    with st.spinner("Analyzing files and organizing Google Drive..."):
        try:
            results = organize_google_drive()
            st.success("File organization completed successfully!")
        except Exception as e:
            st.error("An error occurred while organizing files.")
            st.exception(e)
            results = []

  
    # Results Summary

    if results:
        st.subheader("📊 Organization Results")

        total_files = len(results)
        auto_moved = sum(1 for r in results if r["predicted_category"] != "Needs_Review")
        needs_review = total_files - auto_moved

        st.markdown(
            f"""
            **Summary**
            - Total files processed: **{total_files}**
            - Auto-organized: **{auto_moved}**
            - Sent to Needs_Review: **{needs_review}**
            """
        )

        st.markdown("---")

        
        # Per-file Results

        for item in results:
            with st.container():
                st.markdown(f"### 📄 {item['file_name']}")
                st.write(f"**Predicted Category:** {item['predicted_category']}")
                st.write(f"**Confidence Score:** {item['confidence']}")
                st.write(f"**Action Taken:** {item['status']}")
                st.markdown("---")

    else:
        st.warning("⚠️ No eligible files were found to organize.")


# Footer / Notes

st.markdown(
    """
    ---
    **Notes**
    - PDF, DOCX, and TXT files are analyzed using extracted text and AI/NLP  
    - Image and unsupported files are routed to **Needs_Review**  
    - Confidence-based routing ensures **safe and explainable automation**
    """
)
