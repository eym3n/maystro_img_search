"""
Maystro Image Search - Streamlit App

A beautiful product image search application.
"""

import os
import streamlit as st
from dotenv import load_dotenv
from image_search import search_product_images

# Load environment variables
load_dotenv()

API_KEY = os.getenv("CSE_API_KEY")
SEARCH_ENGINE_ID = os.getenv("CSE_ID")

# Page configuration
st.set_page_config(
    page_title="Maystro Image Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for styling
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    .stApp {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0d0d1f 100%);
        font-family: 'Outfit', sans-serif;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
        margin-bottom: 2rem;
    }
    
    .main-header h1 {
        font-family: 'Outfit', sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(120deg, #00d4ff, #7c3aed, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    
    .main-header p {
        color: #a0aec0;
        font-size: 1.1rem;
        font-weight: 300;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 12px;
        color: #fff;
        font-family: 'Outfit', sans-serif;
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #7c3aed;
        box-shadow: 0 0 20px rgba(124, 58, 237, 0.3);
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #64748b;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #a855f7 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(124, 58, 237, 0.4);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(15, 15, 35, 0.95);
        border-right: 1px solid rgba(124, 58, 237, 0.2);
    }
    
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #e2e8f0;
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
    }
    
    /* Image card styling */
    .image-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(124, 58, 237, 0.2);
        border-radius: 16px;
        padding: 1rem;
        transition: all 0.3s ease;
        margin-bottom: 1rem;
    }
    
    .image-card:hover {
        border-color: rgba(124, 58, 237, 0.5);
        box-shadow: 0 8px 32px rgba(124, 58, 237, 0.15);
        transform: translateY(-4px);
    }
    
    .image-card img {
        border-radius: 12px;
        width: 100%;
        object-fit: cover;
    }
    
    /* Stats badges */
    .stats-container {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin: 1.5rem 0;
    }
    
    .stat-badge {
        background: rgba(124, 58, 237, 0.15);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 100px;
        padding: 0.5rem 1.25rem;
        color: #c4b5fd;
        font-size: 0.9rem;
        font-weight: 500;
    }
    
    .stat-badge.success {
        background: rgba(16, 185, 129, 0.15);
        border-color: rgba(16, 185, 129, 0.3);
        color: #6ee7b7;
    }
    
    .stat-badge.warning {
        background: rgba(245, 158, 11, 0.15);
        border-color: rgba(245, 158, 11, 0.3);
        color: #fcd34d;
    }
    
    /* Slider styling */
    .stSlider > div > div > div > div {
        background: #7c3aed;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 4rem 2rem;
        color: #64748b;
    }
    
    .empty-state .icon {
        font-size: 4rem;
        margin-bottom: 1rem;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        color: #a0aec0;
    }
    
    /* Labels */
    .stTextInput label, .stSlider label {
        color: #a0aec0 !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Initialize session state
if "search_results" not in st.session_state:
    st.session_state.search_results = None
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

# Sidebar for settings
with st.sidebar:
    st.markdown("## 🎛️ Settings")
    st.markdown("---")

    num_images = st.slider(
        "Number of images",
        min_value=1,
        max_value=10,
        value=6,
        help="Maximum images to fetch (up to 10)",
    )

    columns_count = st.slider(
        "Grid columns",
        min_value=2,
        max_value=4,
        value=3,
        help="Number of columns in image grid",
    )

    st.markdown("---")
    st.markdown(
        """
    <div style="color: #64748b; font-size: 0.85rem; text-align: center;">
        <p>Built with ❤️ by Maystro</p>
        <p style="font-size: 0.75rem;">Powered by Google Custom Search</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

# Main content
st.markdown(
    """
<div class="main-header">
    <h1>🔍 Maystro Image Search</h1>
    <p>Find high-quality product images instantly</p>
</div>
""",
    unsafe_allow_html=True,
)

# Search form
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    with st.form("search_form", clear_on_submit=False):
        product_query = st.text_input(
            "Product Name or Reference",
            placeholder="e.g., iPhone 15 Pro Max, SKU-12345, Blue sneakers...",
            label_visibility="collapsed",
        )

        search_clicked = st.form_submit_button(
            "🔍 Search Images", use_container_width=True
        )

# Handle search
if search_clicked and product_query:
    if not API_KEY or not SEARCH_ENGINE_ID:
        st.error(
            "⚠️ API configuration missing. Please set API_KEY and SEARCH_ENGINE_ID environment variables."
        )
    else:
        with st.spinner("🔍 Searching for images..."):
            result = search_product_images(
                product_name=product_query,
                api_key=API_KEY,
                search_engine_id=SEARCH_ENGINE_ID,
                num_images=num_images,
            )
            st.session_state.search_results = result
            st.session_state.last_query = product_query

# Display results
if st.session_state.search_results:
    result = st.session_state.search_results
    query = st.session_state.last_query

    if result.error:
        st.error(f"❌ Error: {result.error}")
    else:
        # Stats badges
        st.markdown(
            f"""
        <div class="stats-container">
            <span class="stat-badge">🔎 Query: <strong>{query}</strong></span>
            <span class="stat-badge success">✅ Found: <strong>{result.found_count}</strong> images</span>
            {"<span class='stat-badge warning'>🚫 Blocked: <strong>" + str(result.blocked_count) + "</strong> invalid URLs</span>" if result.blocked_count > 0 else ""}
        </div>
        """,
            unsafe_allow_html=True,
        )

        if result.image_urls:
            # Image grid
            cols = st.columns(columns_count)

            for idx, img_url in enumerate(result.image_urls):
                with cols[idx % columns_count]:
                    st.markdown(
                        f"""
                    <div class="image-card">
                        <img src="{img_url}" alt="Product image {idx + 1}" 
                             onerror="this.onerror=null; this.src='https://via.placeholder.com/400x300?text=Image+Not+Available';">
                    </div>
                    """,
                        unsafe_allow_html=True,
                    )

                    with st.expander(f"📋 Image {idx + 1} URL"):
                        st.code(img_url, language=None)
        else:
            st.markdown(
                """
            <div class="empty-state">
                <div class="icon">🔍</div>
                <h3>No images found</h3>
                <p>Try a different search term or check your API configuration</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

elif not search_clicked:
    # Empty state
    st.markdown(
        """
    <div class="empty-state">
        <div class="icon">📸</div>
        <h3 style="color: #a0aec0; margin-bottom: 0.5rem;">Ready to search</h3>
        <p>Enter a product name or reference above to find images</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
