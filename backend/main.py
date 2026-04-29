from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import base64
import time
import os
from typing import Optional
from schema import PDPRequest, PDPResponse, PDPSchema
from pipeline import PDPPipeline

app = FastAPI(title="Mumzworld Bilingual PDP Generator")

# CORS configuration for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default + CRA default
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline
pipeline = PDPPipeline()


@app.get("/")
def root():
    return {"message": "Mumzworld PDP Generator API", "status": "running"}


@app.post("/generate-pdp", response_model=PDPResponse)
async def generate_pdp(
    file: UploadFile = File(...),
    optional_title: Optional[str] = Form(None)
):
    """
    Generate bilingual PDP from product image
    
    - **file**: Product image (JPEG/PNG)
    - **optional_title**: Optional product title hint
    
    Returns structured PDP with EN + AR copy, or null if confidence < 0.6
    """
    start_time = time.time()
    
    try:
        # Read and encode image
        image_bytes = await file.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Run pipeline
        pdp_result = pipeline.generate_pdp(image_base64, optional_title)
        
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        
        if pdp_result is None:
            return PDPResponse(
                success=False,
                data=None,
                error="Insufficient image quality or confidence too low",
                processing_time_ms=processing_time
            )
        
        return PDPResponse(
            success=True,
            data=pdp_result,
            error=None,
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        processing_time = (time.time() - start_time) * 1000
        return PDPResponse(
            success=False,
            data=None,
            error=str(e),
            processing_time_ms=processing_time
        )


@app.get("/health")
def health_check():
    return {"status": "healthy", "pipeline": "ready"}


@app.get("/run-evals")
async def run_evals():
    """
    Run evaluation test cases and return results
    Returns a summary of test results for display in UI
    """
    import base64
    from pathlib import Path
    
    # Define test cases
    test_cases = [
        {
            "name": "Clear Baby Bottle",
            "description": "High quality baby bottle image",
            "expected": "Full PDP with high confidence",
            "type": "easy"
        },
        {
            "name": "Stroller Image",
            "description": "Clear stroller/pram image",
            "expected": "Full PDP with details",
            "type": "easy"
        },
        {
            "name": "Blurry Product",
            "description": "Low quality/blurry baby product",
            "expected": "Low confidence or null",
            "type": "adversarial"
        },
        {
            "name": "Non-Baby Product (Pizza)",
            "description": "Food item - not baby product",
            "expected": "Rejected - not baby product",
            "type": "adversarial"
        },
        {
            "name": "Text-Only Image",
            "description": "Image with only text, no product",
            "expected": "Rejected - insufficient quality",
            "type": "adversarial"
        }
    ]
    
    results = []
    
    for test in test_cases:
        result = {
            "name": test["name"],
            "description": test["description"],
            "expected": test["expected"],
            "type": test["type"],
            "status": "⏭️ Skipped - No test image provided",
            "passed": None,
            "confidence": None,
            "processing_time": None
        }
        results.append(result)
    
    # Summary
    total = len(results)
    passed = sum(1 for r in results if r["passed"] == True)
    failed = sum(1 for r in results if r["passed"] == False)
    skipped = sum(1 for r in results if r["passed"] is None)
    
    return {
        "summary": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate": f"{(passed/total*100) if total > 0 else 0:.1f}%"
        },
        "results": results,
        "note": "To run full evals, add test images to backend/test_images/ folder and run backend/evals.py"
    }


# Test images endpoint for evals UI
TEST_IMAGES_DIR = os.path.join(os.path.dirname(__file__), "test_images")

# Map display names to filenames
TEST_IMAGE_MAP = {
    "Baby bottle":   "bottle.jpg",
    "Stroller":      "stroller.jpg",
    "Baby clothing": "clothing.jpg",
    "Baby toy":      "toy.jpg",
    "Car seat":      "car_seat.jpg",
    "Blurry image":  "blurry.jpg",
    "Pizza photo":   "pizza.jpg",
    "Adult product": "perfume.jpg",
    "Laptop":        "laptop.jpg",
    "Pillow":        "pillow.jpg",
}

@app.get("/test-image/{name}")
async def get_test_image(name: str):
    """Serve test images for evals UI"""
    filename = TEST_IMAGE_MAP.get(name)
    if not filename:
        raise HTTPException(status_code=404, detail="Test image not found")
    
    path = os.path.join(TEST_IMAGES_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Image file not found: {filename}")
    
    return FileResponse(path, media_type="image/jpeg")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
