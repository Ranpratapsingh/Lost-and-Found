"""Semantic search engine for lost and found items."""

import chromadb
from chromadb.config import Settings
import numpy as np
from typing import List, Dict, Tuple
from embeddings import EmbeddingManager
from llm_generator import LLMDescriptionGenerator
import os

class SemanticSearchEngine:
    """Multi-modal semantic search engine for lost items."""
    
    def __init__(self, collection_name: str = "lost_items"):
        """Initialize the search engine."""
        self.collection_name = collection_name
        self.embedding_manager = EmbeddingManager()
        self.llm_generator = LLMDescriptionGenerator()
        
        # Initialize ChromaDB
        self.client = chromadb.Client()
        self.collection = None
        self.initialize_collection()
    
    def initialize_collection(self):
        """Initialize or get existing collection."""
        try:
            self.collection = self.client.get_collection(self.collection_name)
        except:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
    
    def add_items(self, items: List[Dict]) -> bool:
        """
        Add items to the vector database.
        
        Args:
            items: List of item dictionaries with 'title', 'description', etc.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            documents = []
            metadatas = []
            ids = []
            
            for idx, item in enumerate(items):
                doc_id = f"item_{len(self.collection.get()['ids']) + idx}"
                
                # Create comprehensive document from item data
                document = f"{item.get('title', '')} - {item.get('description', '')}"
                documents.append(document)
                
                # Store metadata
                metadatas.append({
                    "title": str(item.get('title', '')),
                    "category": str(item.get('category', 'unknown')),
                    "description": str(item.get('description', '')),
                    "source": str(item.get('source', 'database'))
                })
                
                ids.append(doc_id)
            
            # Generate embeddings
            embeddings = self.embedding_manager.encode_text(documents)
            
            # Add to collection
            self.collection.add(
                documents=documents,
                embeddings=embeddings.tolist() if isinstance(embeddings, np.ndarray) else embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            return True
        except Exception as e:
            print(f"Error adding items: {e}")
            return False
    
    def search(self, query: str, n_results: int = 5, 
               similarity_threshold: float = 0.3) -> List[Dict]:
        """
        Search for items matching the query.
        
        Args:
            query: Search query describing lost item
            n_results: Number of results to return
            similarity_threshold: Minimum similarity score
        
        Returns:
            List of matching items with explanations
        """
        try:
            # Encode query
            query_embedding = self.embedding_manager.encode_text([query])[0]
            
            # Query collection
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=n_results
            )
            
            # Process and rank results
            processed_results = []
            
            for i, (doc, metadata, distance) in enumerate(zip(
                results.get('documents', [[]])[0],
                results.get('metadatas', [[]])[0],
                results.get('distances', [[]])[0]
            )):
                # Convert distance to similarity (ChromaDB returns distance, not similarity)
                similarity = 1 - distance if distance is not None else 0.5
                
                if similarity >= similarity_threshold:
                    explanation = self.llm_generator.generate_ai_explanation(
                        query, doc, similarity
                    )
                    
                    processed_results.append({
                        "rank": i + 1,
                        "title": metadata.get('title', ''),
                        "category": metadata.get('category', ''),
                        "description": metadata.get('description', ''),
                        "item_text": doc,
                        "similarity_score": float(similarity),
                        "explanation": explanation,
                        "match_strength": self._get_match_strength(similarity)
                    })
            
            return processed_results
        
        except Exception as e:
            print(f"Error searching: {e}")
            return []
    
    def advanced_search(self, query: str, category_filter: str = None, 
                       min_similarity: float = 0.3, top_k: int = 10) -> List[Dict]:
        """
        Advanced search with filtering and ranking.
        
        Args:
            query: Search query
            category_filter: Optional category to filter by
            min_similarity: Minimum similarity threshold
            top_k: Number of top results
        
        Returns:
            Ranked list of results
        """
        results = self.search(query, n_results=top_k * 2, similarity_threshold=min_similarity)
        
        # Filter by category if provided
        if category_filter:
            results = [r for r in results if r['category'].lower() == category_filter.lower()]
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return results[:top_k]
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection."""
        try:
            data = self.collection.get()
            return {
                "total_items": len(data.get('ids', [])),
                "collection_name": self.collection_name,
                "embedding_dimension": self.embedding_manager.embedding_dim,
                "categories": list(set([m.get('category', 'unknown') 
                                       for m in data.get('metadatas', [])]))
            }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {}
    
    def clear_collection(self) -> bool:
        """Clear all items from collection."""
        try:
            self.client.delete_collection(self.collection_name)
            self.initialize_collection()
            return True
        except Exception as e:
            print(f"Error clearing collection: {e}")
            return False
    
    @staticmethod
    def _get_match_strength(similarity: float) -> str:
        """Convert similarity score to human-readable strength."""
        if similarity >= 0.85:
            return "🔥 Excellent Match"
        elif similarity >= 0.70:
            return "✅ Good Match"
        elif similarity >= 0.55:
            return "📌 Acceptable Match"
        elif similarity >= 0.40:
            return "🔹 Weak Match"
        else:
            return "❓ Very Weak Match"


class SearchResult:
    """Data class for search results."""
    
    def __init__(self, rank: int, title: str, category: str, description: str,
                 similarity_score: float, explanation: str, match_strength: str):
        self.rank = rank
        self.title = title
        self.category = category
        self.description = description
        self.similarity_score = similarity_score
        self.explanation = explanation
        self.match_strength = match_strength
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "rank": self.rank,
            "title": self.title,
            "category": self.category,
            "description": self.description,
            "similarity_score": self.similarity_score,
            "explanation": self.explanation,
            "match_strength": self.match_strength
        }


def get_search_engine() -> SemanticSearchEngine:
    """Convenience function to get search engine."""
    return SemanticSearchEngine()

if __name__ == "__main__":
    # Test search engine
    engine = SemanticSearchEngine()
    
    # Add sample items
    sample_items = [
        {"title": "Black Backpack", "description": "Black backpack with laptop compartment", "category": "bags"},
        {"title": "Silver Headphones", "description": "Wireless over-ear headphones, silver", "category": "electronics"},
        {"title": "Blue Water Bottle", "description": "Blue water bottle, steel", "category": "accessories"},
    ]
    
    engine.add_items(sample_items)
    
    # Test search
    results = engine.search("lost my backpack", n_results=3)
    print("\n🔍 Search Results:")
    for result in results:
        print(f"\n{result['rank']}. {result['title']}")
        print(f"   Category: {result['category']}")
        print(f"   Similarity: {result['similarity_score']:.2%}")
        print(f"   {result['match_strength']}")
        print(f"   💡 {result['explanation']}")
