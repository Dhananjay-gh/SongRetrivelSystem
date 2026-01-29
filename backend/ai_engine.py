from sentence_transformers import SentenceTransformer
import json

# Load the model once (Global)
# 'paraphrase-multilingual-MiniLM-L12-v2' is great for Indian languages
print("⏳ Loading AI Model... (This happens once)")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2') 
print("✅ AI Model Loaded!")

def generate_embedding(text):
    """
    Converts input text (lyrics/context) into a vector.
    Returns: List of floats
    """
    if not text or not isinstance(text, str):
        return []
    
    # Generate embedding
    embedding = model.encode(text)
    
    # Convert numpy array to list for JSON storage
    return embedding.tolist()
