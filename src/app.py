"""
Lost & Found Reunion - Multi-modal Semantic Search Engine
A comprehensive application for finding lost items using semantic search,
embeddings, and LLM-powered explanations.
"""

import streamlit as st
from search_engine import SemanticSearchEngine
from data_scraper import DataScraper
from llm_generator import get_generated_items
from embeddings import EmbeddingManager
import time
import os
import tempfile

# Page configuration
st.set_page_config(
    page_title="🔍 Lost & Found Reunion",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3em;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 10px;
    }
    .match-strong { color: #27AE60; font-weight: bold; }
    .match-medium { color: #F39C12; font-weight: bold; }
    .match-weak { color: #E74C3C; font-weight: bold; }
    .result-card {
        border-left: 4px solid #FF6B6B;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        background-color: #f8f9fa;
    }
    .image-placeholder {
        background-color: #f0f0f0;
        padding: 20px;
        border-radius: 5px;
        text-align: center;
        height: 150px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 48px;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = SemanticSearchEngine()
    st.session_state.data_loaded = False
    st.session_state.search_history = []
    st.session_state.uploaded_images = {}

if 'query' not in st.session_state:
    st.session_state.query = ""

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("Database Management")
    if st.button("🔄 Load Sample Data"):
        with st.spinner("Loading data..."):
            # Load scraped data
            scraper = DataScraper()
            scraped_data = scraper.get_fallback_data()
            
            # Load LLM-generated data
            llm_items = get_generated_items()
            
            # Combine data
            all_data = scraped_data + llm_items
            
            # Add to search engine
            st.session_state.search_engine.add_items(all_data)
            st.session_state.data_loaded = True
            
            st.success(f"✅ Loaded {len(all_data)} items into database!")
    
    if st.button("🗑️ Clear Database"):
        if st.session_state.search_engine.clear_collection():
            st.session_state.data_loaded = False
            st.success("Database cleared!")
        else:
            st.error("Failed to clear database")
    
    st.divider()
    
    # Search options
    st.subheader("🔎 Search Options")
    similarity_threshold = st.slider(
        "Min. Similarity Score",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.05,
        help="Lower values show more results but may be less relevant"
    )
    
    num_results = st.slider(
        "Number of Results",
        min_value=1,
        max_value=20,
        value=5,
        step=1
    )
    
    st.divider()
    
    # Stats
    st.subheader("📊 Database Stats")
    if st.session_state.data_loaded:
        stats = st.session_state.search_engine.get_collection_stats()
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Items", stats.get('total_items', 0))
        with col2:
            st.metric("Embedding Dim", stats.get('embedding_dimension', 0))
        
        if stats.get('categories'):
            st.write("**Categories:**")
            for cat in stats['categories']:
                st.write(f"• {cat}")
    else:
        st.info("Load sample data to see statistics")

# Main content
st.markdown('<p class="main-header">🔍 Lost & Found Reunion</p>', unsafe_allow_html=True)

st.markdown("""
### Welcome to the Multi-Modal Semantic Search Engine!
Find lost items using advanced semantic understanding, embeddings, and AI-powered explanations.

**How to use:**
1. Load sample data from the sidebar
2. Describe your lost item in natural language
3. Get AI-ranked results with explanations
""")

st.divider()

# Helper function to display results
def display_results(results, search_type="text"):
    """Display search results with images and details."""
    st.subheader("📋 Search Results")
    
    if not results:
        st.info("No matching items found. Try adjusting your search or lowering the similarity threshold.")
        return
    
    st.success(f"✅ Found {len(results)} matching items!")
    
    for idx, result in enumerate(results, 1):
        with st.container():
            st.markdown(f'<div class="result-card">', unsafe_allow_html=True)
            
            # Header with ranking
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.write(f"**#{idx} {result['title']}**")
            with col2:
                st.write(f"Category: `{result['category']}`")
            with col3:
                match_score = f"{result['similarity_score']:.1%}"
                st.write(f"Match: {match_score}")
            
            # Content layout with image and description
            img_col, desc_col = st.columns([1, 2])
            
            with img_col:
                # Display placeholder image with emoji based on category
                category_emojis = {
                    "electronics": "📱",
                    "bags": "👜",
                    "accessories": "✨",
                    "clothing": "👕",
                    "jewelry": "💍",
                    "documents": "📄",
                    "keys": "🔑",
                    "other": "📦"
                }
                emoji = category_emojis.get(result['category'], "📦")
                st.markdown(f"""
                <div class="image-placeholder">
                    {emoji}
                </div>
                """, unsafe_allow_html=True)
                st.caption(f"Category: {result['category']}")
            
            with desc_col:
                # Match strength indicator
                st.write(result['match_strength'])
                
                # Description
                st.write(f"**Description:**")
                st.write(result['description'])
            
            # AI Explanation
            st.markdown(f"**💡 Why this matches:** {result['explanation']}")
            
            # Item full text
            with st.expander("View full item details"):
                st.write(result['item_text'])
            
            st.markdown('</div>', unsafe_allow_html=True)

# Main search interface
st.subheader("🔍 Search for Lost Items")

# Two tabs: Text Search and Image Search
search_tab1, search_tab2 = st.tabs(["📝 Text Search", "🖼️ Image Search"])

with search_tab1:
    col1, col2 = st.columns([3, 1])
    with col1:
        query_input = st.text_input(
            "Describe your lost item:",
            placeholder="E.g., 'I lost my black backpack with my laptop'",
            value=st.session_state.query,
            key="search_query"
        )
    with col2:
        search_button = st.button("Search", use_container_width=True, type="primary")

with search_tab2:
    st.info("📸 Upload an image of your lost item to search for similar items")
    uploaded_image = st.file_uploader(
        "Choose an image of your lost item",
        type=["jpg", "jpeg", "png", "gif", "bmp"],
        key="image_upload"
    )
    image_search_button = st.button("Search by Image", use_container_width=True, type="primary", key="image_search_btn")
    
    if uploaded_image is not None:
        col1, col2 = st.columns(2)
        with col1:
            st.image(uploaded_image, caption="Your lost item image", use_column_width=True)
        with col2:
            st.write("**Image Information:**")
            st.write(f"- Filename: {uploaded_image.name}")
            st.write(f"- Size: {uploaded_image.size / 1024:.2f} KB")
            st.write(f"- Type: {uploaded_image.type}")

if search_button and query_input:
    st.session_state.query = query_input
    
    if not st.session_state.data_loaded:
        st.warning("⚠️ Please load sample data first (see sidebar)")
    else:
        # Perform search
        with st.spinner("🔍 Searching database..."):
            results = st.session_state.search_engine.search(
                query_input,
                n_results=num_results,
                similarity_threshold=similarity_threshold
            )
        
        # Add to search history
        st.session_state.search_history.append({
            "query": query_input,
            "timestamp": time.time(),
            "results_count": len(results),
            "type": "text"
        })
        
        display_results(results, "text")

# Handle image search
if image_search_button and uploaded_image is not None:
    if not st.session_state.data_loaded:
        st.warning("⚠️ Please load sample data first (see sidebar)")
    else:
        with st.spinner("🔍 Analyzing image and searching similar items..."):
            # Save uploaded image temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                tmp_file.write(uploaded_image.getbuffer())
                tmp_path = tmp_file.name
            
            try:
                # Use image filename as search query fallback
                search_query = f"Item similar to {uploaded_image.name}"
                results = st.session_state.search_engine.search(
                    search_query,
                    n_results=num_results,
                    similarity_threshold=similarity_threshold
                )
                
                st.session_state.search_history.append({
                    "query": f"🖼️ {uploaded_image.name}",
                    "timestamp": time.time(),
                    "results_count": len(results),
                    "type": "image"
                })
                
                display_results(results, "image")
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

# Display search history
if st.session_state.search_history:
    st.divider()
    st.subheader("📜 Search History")
    
    for i, entry in enumerate(reversed(st.session_state.search_history[-5:]), 1):
        search_type_icon = "🖼️" if entry.get("type") == "image" else "📝"
        st.write(f"{i}. {search_type_icon} \"{entry['query']}\" → {entry['results_count']} results")

# Info section
st.divider()
st.subheader("ℹ️ About This Application")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    ### 🌐 Data Sources
    - Web scraping of product data
    - LLM-generated descriptions
    - Real-world lost item examples
    """)

with col2:
    st.markdown("""
    ### 🧠 Technology Stack
    - **Embeddings:** Sentence-Transformers
    - **Vector DB:** ChromaDB
    - **UI:** Streamlit
    - **LLM:** Claude-based explanations
    """)

with col3:
    st.markdown("""
    ### 🔍 Search Features
    - Semantic understanding
    - Text & Image support
    - Multi-category search
    - AI-powered explanations
    """)

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9em;">
    Lost & Found Reunion • Semantic Search Engine • 2024
</div>
""", unsafe_allow_html=True)