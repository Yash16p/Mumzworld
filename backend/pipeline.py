import google.generativeai as genai
import json
import base64
import os
from typing import Optional, Dict, Any
from schema import PDPSchema
from dotenv import load_dotenv
from PIL import Image
import io
from retriever import retrieve_similar, format_examples_for_prompt

load_dotenv()


class PDPPipeline:
    """
    2-stage Gemini pipeline for bilingual PDP generation
    
    Architecture Decision: Why 2 stages?
    - Stage 1 (Vision): Extract what we SEE (observation)
    - Stage 2 (Copywriting): Generate how we DESCRIBE (creative)
    
    Benefit: Separates concerns, allows focused prompting for each task
    Tradeoff: 2 API calls = slower, but higher quality output
    """
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise Exception("GEMINI_API_KEY not found in .env file")
        
        genai.configure(api_key=api_key)
        
        # Safety settings: Allow all content (baby products are safe)
        # Why BLOCK_NONE: Gemini sometimes over-blocks innocent baby product images
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            },
        ]
        
        # Generation config optimized for speed + quality
        # Temperature 0.3: Lower = more focused, faster, less creative (good for factual descriptions)
        # Top_p 0.85: Nucleus sampling for diversity without randomness
        # Top_k 30: Limit token choices for faster generation
        # Candidate_count 1: Don't generate multiple options (saves time)
        # Response_mime_type: Force JSON output format
        generation_config = {
            "temperature": 0.3,
            "top_p": 0.85,
            "top_k": 30,
            "candidate_count": 1,
            "response_mime_type": "application/json",  # Force JSON output
        }
        
        # Model choice: gemini-2.5-flash
        # Why Flash: Fastest Gemini model, sufficient for this task
        # Why 2.5: Latest version, better vision quality
        # Tradeoff: Flash is less capable than Pro, but 10x faster
        try:
            self.model = genai.GenerativeModel(
                'models/gemini-2.5-flash',
                safety_settings=safety_settings,
                generation_config=generation_config
            )
            print(f"[SUCCESS] Successfully initialized model: gemini-2.5-flash")
        except Exception as e:
            # Fallback to 2.0 if 2.5 not available
            try:
                self.model = genai.GenerativeModel(
                    'models/gemini-2.0-flash',
                    safety_settings=safety_settings,
                    generation_config=generation_config
                )
                print(f"[SUCCESS] Successfully initialized model: gemini-2.0-flash")
            except Exception as e2:
                raise Exception(f"Failed to initialize Gemini model: {e2}")
    
    def _base64_to_image(self, image_base64: str) -> Image.Image:
        """Convert base64 string to PIL Image with error handling"""
        try:
            image_bytes = base64.b64decode(image_base64)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if needed (handles RGBA, grayscale, CMYK, etc.)
            if image.mode not in ('RGB', 'RGBA'):
                image = image.convert('RGB')
            
            return image
        except Exception as e:
            print(f"[ERROR] Image loading error: {e}")
            raise Exception(f"Cannot load image: {e}")
    
    def stage1_extract_attributes(self, image_base64: str, optional_title: Optional[str] = None) -> Dict[str, Any]:
        """
        Stage 1: Extract raw product attributes from image using Gemini Vision
        Returns unstructured JSON with product details
        """
        
        prompt = """You are a product attribute extraction expert for baby/kids products.
Extract visible product attributes from the image.

CRITICAL RULES:
1. Return ONLY valid JSON - no explanatory text, comments, or notes
2. Use ONLY English in all fields - no Japanese, Arabic, or other languages in Stage 1
3. Do NOT add any text after array elements (e.g., "item1", "item2"<NO TEXT HERE>])
4. If uncertain about a feature, simply omit it from the array

CONFIDENCE SCORING - BE REALISTIC:
- 0.8-1.0 = Product is clearly visible, can identify type and features
- 0.6-0.7 = Product visible but some details unclear
- 0.4-0.5 = Poor image quality or unclear product
- 0.0-0.3 = Cannot identify product reliably

Focus on: product type, visible features, materials (if obvious), age suitability indicators.

Return ONLY this JSON structure with NO additional text:
{
  "product_name": "string or null",
  "visible_features": ["feature1", "feature2"],
  "materials": ["material1"],
  "age_indicators": ["age info"],
  "category": "string",
  "is_baby_product": true/false,
  "confidence": 0.0-1.0,
  "uncertain_attributes": ["major uncertainties only"]
}

Extract all product attributes from this image."""

        if optional_title:
            prompt += f"\n\nOptional context: {optional_title}"
        
        try:
            # Convert base64 to PIL Image
            image = self._base64_to_image(image_base64)
            
            # Generate content with image
            response = self.model.generate_content([prompt, image])
            
            # Check if response was blocked
            if not response.text:
                print(f"[WARNING] Response blocked or empty. Prompt feedback: {response.prompt_feedback}")
                return {
                    "product_name": None,
                    "visible_features": [],
                    "materials": [],
                    "age_indicators": [],
                    "category": "unknown",
                    "is_baby_product": False,
                    "confidence": 0.3,
                    "uncertain_attributes": ["Content was blocked or empty"]
                }
            
            # Parse JSON from response
            raw_text = response.text
            print(f"[STAGE1] Stage 1 raw response: {raw_text[:200]}...")  # Log first 200 chars
            
            # Extract JSON if wrapped in markdown
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```")[1].split("```")[0].strip()
            
            # Robust JSON extraction: Find the first { and last } to extract only the JSON object
            first_brace = raw_text.find("{")
            last_brace = raw_text.rfind("}")
            
            if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                raw_text = raw_text[first_brace:last_brace + 1]
            
            # Remove non-ASCII characters (Japanese, Arabic, etc.)
            import re
            raw_text = re.sub(r'[^\x00-\x7F]+', '', raw_text)
            
            # Fix malformed arrays: remove any text between closing quote and closing bracket/comma
            # This fixes: "item"furlough"] → "item"]
            # Also fixes: "item" furlough"] → "item"]
            raw_text = re.sub(r'"([^"]*)"[a-zA-Z\s]+(\])', r'"\1"\2', raw_text)
            raw_text = re.sub(r'"([^"]*)"[a-zA-Z\s]+(,)', r'"\1"\2', raw_text)
            
            parsed_data = json.loads(raw_text)
            print(f"[SUCCESS] Stage 1 parsed successfully: {parsed_data.get('product_name', 'N/A')}")
            return parsed_data
        except json.JSONDecodeError as e:
            print(f"[ERROR] JSON parsing error: {e}")
            if 'raw_text' in locals():
                print(f"Raw text was: {raw_text}")  # Print full text for debugging
            return {
                "product_name": None,
                "visible_features": [],
                "materials": [],
                "age_indicators": [],
                "category": "unknown",
                "is_baby_product": False,
                "confidence": 0.3,
                "uncertain_attributes": ["Failed to parse attributes"]
            }
        except Exception as e:
            print(f"[ERROR] Stage 1 error: {e}")
            return {
                "product_name": None,
                "visible_features": [],
                "materials": [],
                "age_indicators": [],
                "category": "unknown",
                "is_baby_product": False,
                "confidence": 0.2,
                "uncertain_attributes": [f"Error: {str(e)}"]
            }
    
    def stage2_structure_pdp(self, raw_attributes: Dict[str, Any], similar_products: list = None) -> Optional[PDPSchema]:
        """
        Stage 2: Transform raw attributes into structured bilingual PDP
        Generates EN + AR copy separately (never translated from each other)
        Uses RAG to ground output in Mumzworld's catalog voice
        Validates against Pydantic schema
        
        Args:
            raw_attributes: Extracted attributes from Stage 1
            similar_products: Retrieved similar products for style grounding (RAG)
        """
        
        # Format RAG examples if available
        examples_text = ""
        if similar_products:
            examples_text = format_examples_for_prompt(similar_products)
        
        prompt = f"""You are a bilingual (English + Arabic) PDP copywriter for Mumzworld, a baby/kids e-commerce platform.
Generate product descriptions in BOTH languages INDEPENDENTLY - never translate one from the other.

CONFIDENCE SCORING - BE REALISTIC:
- 0.85-1.0: Clear product image, most details visible
- 0.70-0.84: Good image quality, minor details missing (brand, exact dimensions)
- 0.60-0.69: Acceptable quality, some guessing required
- Below 0.60: Poor quality, too much uncertainty

UNCERTAINTY FLAGS - Only flag MAJOR issues:
- Add "Brand not visible" ONLY if you truly cannot see any brand
- Add "Exact dimensions unknown" if no measurements visible
- Add "Material uncertain" if material is completely unclear
- DO NOT over-flag minor uncertainties

CONTENT RULES:
1. Generate English copy natively in English
2. Generate Arabic copy natively in Arabic (proper native Arabic script)
3. 4-5 bullet points per language highlighting key features
4. Age range must be specific (e.g., "0-6 months", "2-4 years")
5. Match the tone, structure, and level of detail from the style reference examples below

{examples_text}

Transform these raw attributes into a structured bilingual PDP:

{json.dumps(raw_attributes, indent=2, ensure_ascii=False)}

Return ONLY valid JSON matching this exact schema:
{{
  "title_en": "string",
  "title_ar": "string in Arabic script",
  "bullets_en": ["string", "string", "string", "string"],
  "bullets_ar": ["string in Arabic", "string in Arabic", "string in Arabic", "string in Arabic"],
  "age_range": "string",
  "category": "string",
  "confidence_score": 0.0-1.0,
  "uncertainty_flags": ["string"]
}}

Generate native English and native Arabic copy. Be REALISTIC with confidence - if you can see the product clearly, score should be 0.7+"""

        try:
            response = self.model.generate_content(prompt)
            
            # Check if response was blocked
            if not response.text:
                print(f"[WARNING] Stage 2 response blocked or empty")
                return None
            
            # Parse and validate
            raw_text = response.text
            print(f"[STAGE2] Stage 2 raw response: {raw_text[:200]}...")  # Log first 200 chars
            
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```")[1].split("```")[0].strip()
            
            pdp_data = json.loads(raw_text)
            print(f"[SUCCESS] Stage 2 parsed successfully")
            
            # Validate with Pydantic
            pdp_schema = PDPSchema(**pdp_data)
            
            # Return null if confidence too low
            if pdp_schema.confidence_score and pdp_schema.confidence_score < 0.6:
                print(f"[WARNING] Confidence too low: {pdp_schema.confidence_score}")
                return None
                
            return pdp_schema
        except (json.JSONDecodeError, Exception) as e:
            print(f"[ERROR] Stage 2 error: {e}")
            if 'raw_text' in locals():
                print(f"Raw text was: {raw_text[:500]}")
            return None
    
    def generate_pdp(self, image_base64: str, optional_title: Optional[str] = None) -> Optional[PDPSchema]:
        """
        Full pipeline: image → attributes → RAG retrieval → structured bilingual PDP
        Returns None if confidence too low or validation fails
        
        Pipeline Flow:
        1. Stage 1: Extract product attributes from image (vision)
        2. RAG: Retrieve similar products from KB for style grounding
        3. Stage 2: Generate bilingual PDP using attributes + RAG examples
        
        Design Decision: Why return None instead of throwing exception?
        - None = "I don't know" (valid response for bad images)
        - Exception = system error (unexpected failure)
        
        This allows graceful handling of out-of-scope inputs (pizza, blurry images)
        """
        try:
            # Stage 1: Extract attributes
            raw_attributes = self.stage1_extract_attributes(image_base64, optional_title)
            
            # Early rejection: Not a baby product or too uncertain
            # Why check here: Saves Stage 2 API call if we know it will fail
            # Threshold 0.5: Below this, Stage 1 itself is too uncertain to proceed
            if not raw_attributes.get("is_baby_product", False) or raw_attributes.get("confidence", 0) < 0.5:
                print(f"Not a baby product or low confidence: {raw_attributes.get('confidence', 0)}")
                return None  # Explicit "I don't know" - not an error
            
            # RAG: Retrieve similar products for style grounding
            # Why here: After Stage 1 extracts category/features, before Stage 2 generates copy
            # This grounds Stage 2 output in Mumzworld's actual catalog voice
            category = raw_attributes.get("category", "")
            features = raw_attributes.get("visible_features", [])
            similar_products = retrieve_similar(category, features, top_k=3)
            
            if similar_products:
                print(f"[RAG] RAG: Using {len(similar_products)} examples for style grounding")
            else:
                print(f"[WARNING] RAG: No similar products found, generating without style reference")
            
            # Stage 2: Structure PDP with RAG examples
            pdp = self.stage2_structure_pdp(raw_attributes, similar_products)
            
            # Add RAG sources to result for transparency
            if pdp and similar_products:
                pdp.rag_sources = [p.get("title_en", "Unknown") for p in similar_products]
            
            return pdp  # May be None if Stage 2 confidence < 0.6
            
        except Exception as e:
            # Unexpected errors (network, parsing, etc.)
            print(f"Pipeline error: {e}")
            return None  # Fail gracefully, don't crash
