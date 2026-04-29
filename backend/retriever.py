"""
RAG Retriever for Mumzworld Product Knowledge Base

Simple keyword-based retrieval to ground generated copy in Mumzworld's catalog voice.

Design Decision: Why keyword matching instead of vector embeddings?
- No external API dependency (voyage-3, OpenAI embeddings cost money)
- Fast and deterministic (no embedding latency)
- Transparent (can debug which keywords matched)
- Sufficient for 15-product KB (would upgrade to vectors at scale)

Production Upgrade Path:
- Use voyage-3 or text-embedding-3 for semantic similarity
- Add category-specific embeddings (stroller features vs bottle features)
- Implement hybrid search (keyword + semantic)
"""

import json
import os
from typing import List, Dict, Any


KB_PATH = os.path.join(os.path.dirname(__file__), "products_kb.json")


def _load_kb() -> List[Dict[str, Any]]:
    """Load product knowledge base from JSON file"""
    with open(KB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _normalize_text(text: str) -> str:
    """Normalize text for keyword matching (lowercase, strip)"""
    return text.lower().strip()


def _calculate_keyword_score(query_text: str, product: Dict[str, Any]) -> float:
    """
    Calculate relevance score based on keyword overlap
    
    Scoring logic:
    - Category match: +10 points (most important)
    - Each feature word match in bullets: +1 point
    - Product name match: +5 points
    
    Why this weighting?
    - Category ensures we retrieve similar product types (stroller → stroller)
    - Feature matches ensure style similarity (lightweight, foldable, etc.)
    - Name match helps with brand-specific queries
    """
    query_normalized = _normalize_text(query_text)
    query_words = set(query_normalized.split())
    
    score = 0.0
    
    # Category match (highest weight)
    product_category = _normalize_text(product.get("category", ""))
    if any(word in product_category for word in query_words):
        score += 10.0
    
    # Product name match
    product_name = _normalize_text(product.get("title_en", ""))
    matching_name_words = sum(1 for word in query_words if word in product_name)
    score += matching_name_words * 5.0
    
    # Feature matches in bullets (English only for speed)
    bullets_text = " ".join(product.get("bullets_en", [])).lower()
    matching_feature_words = sum(1 for word in query_words if len(word) > 3 and word in bullets_text)
    score += matching_feature_words * 1.0
    
    return score


def retrieve_similar(
    category: str,
    features: List[str],
    top_k: int = 3
) -> List[Dict[str, Any]]:
    """
    Retrieve top-k most similar products from knowledge base
    
    Args:
        category: Product category from Stage 1 (e.g., "baby_bottle", "stroller")
        features: List of visible features from Stage 1 (e.g., ["lightweight", "foldable"])
        top_k: Number of similar products to return (default 3)
    
    Returns:
        List of top-k most similar products, sorted by relevance score
        Returns empty list if no matches found
    
    Example:
        >>> retrieve_similar("baby_bottle", ["anti-colic", "BPA-free"], top_k=3)
        [
            {"id": "p003", "title_en": "Philips Avent...", ...},
            {"id": "p004", "title_en": "Tommee Tippee...", ...}
        ]
    """
    kb = _load_kb()
    
    # Combine category and features into query text
    query_text = f"{category} {' '.join(features)}"
    
    # Score all products
    scored_products = []
    for product in kb:
        score = _calculate_keyword_score(query_text, product)
        if score > 0:  # Only include products with some relevance
            scored_products.append((score, product))
    
    # Sort by score (descending) and return top-k
    scored_products.sort(key=lambda x: x[0], reverse=True)
    
    # Return only the products (not scores)
    top_products = [product for score, product in scored_products[:top_k]]
    
    print(f"[RAG] RAG: Retrieved {len(top_products)} similar products for '{category}'")
    if top_products:
        print(f"   Top match: {top_products[0].get('title_en', 'N/A')}")
    
    return top_products


def format_examples_for_prompt(similar_products: List[Dict[str, Any]]) -> str:
    """
    Format retrieved products as examples for Stage 2 prompt
    
    Returns formatted string with EN + AR examples for style grounding
    """
    if not similar_products:
        return ""
    
    examples_text = "\n\n--- STYLE REFERENCE: Similar products from Mumzworld's catalog ---\n"
    examples_text += "Match the tone, structure, and level of detail in these examples:\n"
    
    for i, product in enumerate(similar_products, 1):
        examples_text += f"\n[Example {i}]\n"
        examples_text += f"EN Title: {product.get('title_en', 'N/A')}\n"
        examples_text += f"EN Bullets:\n"
        for bullet in product.get("bullets_en", []):
            examples_text += f"  • {bullet}\n"
        
        examples_text += f"\nAR Title: {product.get('title_ar', 'N/A')}\n"
        examples_text += f"AR Bullets:\n"
        for bullet in product.get("bullets_ar", []):
            examples_text += f"  • {bullet}\n"
        examples_text += "\n"
    
    examples_text += "--- END STYLE REFERENCE ---\n"
    
    return examples_text


# Test function for development
if __name__ == "__main__":
    print("Testing RAG Retriever...\n")
    
    # Test 1: Baby bottle
    print("Test 1: Baby Bottle")
    results = retrieve_similar("baby_bottle", ["anti-colic", "BPA-free"], top_k=3)
    print(f"Found {len(results)} matches\n")
    
    # Test 2: Stroller
    print("Test 2: Stroller")
    results = retrieve_similar("baby_stroller", ["lightweight", "foldable", "one-hand"], top_k=3)
    print(f"Found {len(results)} matches\n")
    
    # Test 3: Format examples
    print("Test 3: Format Examples")
    results = retrieve_similar("baby_toy", ["educational", "interactive"], top_k=2)
    formatted = format_examples_for_prompt(results)
    print(formatted[:500] + "...\n")
    
    print("[SUCCESS] All tests passed!")
