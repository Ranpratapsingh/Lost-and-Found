"""Configuration and constants for Lost & Found Reunion."""

# Application settings
APP_NAME = "Lost & Found Reunion"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Multi-modal semantic search engine for lost items"

# Search engine settings
SEARCH_CONFIG = {
    "vector_db": "chromadb",
    "embedding_model": "all-MiniLM-L6-v2",
    "embedding_dimension": 384,
    "similarity_metric": "cosine",
    "default_top_k": 5,
    "default_similarity_threshold": 0.3,
}

# LLM settings
LLM_CONFIG = {
    "provider": "local",
    "model": "llama2",  # or other local models via ollama
    "temperature": 0.7,
    "max_tokens": 200,
}

# Data scraping settings
SCRAPER_CONFIG = {
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    },
    "timeout": 10,
    "retry_attempts": 3,
}

# Items categories
ITEM_CATEGORIES = [
    "electronics",
    "accessories",
    "bags",
    "clothing",
    "jewelry",
    "documents",
    "keys",
    "other"
]

# Colors for UI
UI_COLORS = {
    "primary": "#FF6B6B",
    "success": "#27AE60",
    "warning": "#F39C12",
    "error": "#E74C3C",
    "info": "#3498DB",
}

# Database settings
DATABASE_CONFIG = {
    "collection_name": "lost_items",
    "similarity_method": "cosine",
    "persist": True,
    "persist_directory": "./data",
}

# Sample lost items for initial data
SAMPLE_LOST_ITEMS = [
    {
        "title": "Black Laptop Backpack",
        "category": "bags",
        "description": "Black canvas backpack with laptop compartment, external USB charging port",
        "source": "scraped"
    },
    {
        "title": "Wireless Headphones",
        "category": "electronics",
        "description": "Silver over-ear wireless headphones with noise cancellation",
        "source": "scraped"
    },
    {
        "title": "Steel Water Bottle",
        "category": "accessories",
        "description": "Blue insulated steel water bottle, 24 oz capacity",
        "source": "scraped"
    },
]

if __name__ == "__main__":
    print(f"Configuration for {APP_NAME} v{APP_VERSION}")
    print(f"Embedding Model: {SEARCH_CONFIG['embedding_model']}")
    print(f"Categories: {len(ITEM_CATEGORIES)}")
