"""Text and Image embeddings for semantic search."""

import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Union, Tuple
from PIL import Image
import io

class EmbeddingManager:
    """Manage text and image embeddings using pre-trained models."""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """Initialize embedding manager with sentence transformer model."""
        self.model_name = model_name
        self.text_model = SentenceTransformer(model_name)
        self.embedding_dim = self.text_model.get_sentence_embedding_dimension()
    
    def encode_text(self, texts: Union[str, List[str]]) -> np.ndarray:
        """Encode text(s) to embedding vector(s)."""
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.text_model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def encode_multiple_texts(self, texts: List[str]) -> List[np.ndarray]:
        """Encode multiple individual texts."""
        embeddings = self.text_model.encode(texts, convert_to_numpy=True)
        return [emb for emb in embeddings]
    
    def calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """Calculate cosine similarity between two embeddings."""
        # Normalize embeddings
        emb1_norm = embedding1 / np.linalg.norm(embedding1)
        emb2_norm = embedding2 / np.linalg.norm(embedding2)
        
        # Cosine similarity
        similarity = np.dot(emb1_norm, emb2_norm)
        return float(similarity)
    
    def calculate_similarities(self, query_embedding: np.ndarray, 
                              document_embeddings: List[np.ndarray]) -> List[float]:
        """Calculate similarity scores between query and multiple documents."""
        similarities = []
        for doc_emb in document_embeddings:
            sim = self.calculate_similarity(query_embedding, doc_emb)
            similarities.append(sim)
        return similarities
    
    def encode_image(self, image_path: str) -> np.ndarray:
        """
        Encode image to embedding.
        Note: Using text model as fallback since image model requires additional setup.
        In production, use CLIP or similar multimodal models.
        """
        try:
            img = Image.open(image_path)
            # Convert image to text description using PIL metadata if available
            description = f"Image from {image_path}"
            return self.text_model.encode([description])[0]
        except Exception as e:
            print(f"Error encoding image: {e}")
            return np.zeros(self.embedding_dim)
    
    def get_embedding_info(self) -> dict:
        """Get information about the embedding model."""
        return {
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dim,
            "model_type": "sentence-transformers (semantic)",
            "max_seq_length": self.text_model.max_seq_length
        }


class ImageEmbedding:
    """Handle image-specific embeddings and feature extraction."""
    
    def __init__(self):
        """Initialize image embedding processor."""
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    
    def extract_image_features(self, image_path: str) -> dict:
        """Extract features from image."""
        try:
            img = Image.open(image_path)
            
            return {
                "format": img.format,
                "size": img.size,
                "mode": img.mode,
                "description": f"Image: {img.size[0]}x{img.size[1]} {img.mode}",
                "is_valid": True
            }
        except Exception as e:
            return {
                "error": str(e),
                "is_valid": False,
                "description": "Invalid image"
            }
    
    def resize_image(self, image_path: str, size: Tuple[int, int] = (224, 224)) -> Image.Image:
        """Resize image for processing."""
        img = Image.open(image_path)
        return img.resize(size, Image.Resampling.LANCZOS)
    
    def get_image_embedding_from_text(self, image_description: str, 
                                     embedding_manager: EmbeddingManager) -> np.ndarray:
        """Get embedding for image based on text description."""
        return embedding_manager.encode_text(image_description)


class MultimodalEmbedding:
    """Combine text and image embeddings for multimodal search."""
    
    def __init__(self):
        """Initialize multimodal embedding handler."""
        self.text_embedding = EmbeddingManager()
        self.image_embedding = ImageEmbedding()
    
    def encode_item(self, text: str, image_path: str = None, 
                    text_weight: float = 0.7, image_weight: float = 0.3) -> np.ndarray:
        """
        Encode both text and image for an item, combining them.
        
        Args:
            text: Text description
            image_path: Optional path to image
            text_weight: Weight for text embedding (default 0.7)
            image_weight: Weight for image embedding (default 0.3)
        
        Returns:
            Combined embedding vector
        """
        text_emb = self.text_embedding.encode_text(text)
        
        if image_path:
            image_emb = self.text_embedding.encode_image(image_path)
            # Combine embeddings with weights
            combined = (text_weight * text_emb + image_weight * image_emb) / (text_weight + image_weight)
        else:
            combined = text_emb
        
        return combined[0]  # Return single embedding
    
    def get_multimodal_info(self) -> dict:
        """Get information about multimodal setup."""
        return {
            "text_model": self.text_embedding.get_embedding_info(),
            "image_processing": True,
            "combined_approach": "weighted combination of text and image embeddings"
        }


def get_embedding_manager() -> EmbeddingManager:
    """Convenience function to get embedding manager."""
    return EmbeddingManager()

def get_multimodal_embedding() -> MultimodalEmbedding:
    """Convenience function to get multimodal embedding."""
    return MultimodalEmbedding()

if __name__ == "__main__":
    manager = EmbeddingManager()
    
    # Test text embedding
    texts = ["lost black backpack", "found leather wallet", "missing blue headphones"]
    embeddings = manager.encode_text(texts)
    
    print(f"Embedding dimension: {manager.embedding_dim}")
    print(f"Number of embeddings: {len(embeddings)}")
    
    # Test similarity
    query = "lost backpack"
    query_emb = manager.encode_text(query)
    
    for text, emb in zip(texts, embeddings):
        sim = manager.calculate_similarity(query_emb[0], emb)
        print(f"Similarity between '{query}' and '{text}': {sim:.4f}")
