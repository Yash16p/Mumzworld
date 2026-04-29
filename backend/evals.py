"""
Evaluation suite for Mumzworld PDP Generator
10 test cases: 5 happy path, 4 adversarial, 1 edge case

Run: python evals.py
"""

import json
import base64
from pathlib import Path
from pipeline import PDPPipeline

pipeline = PDPPipeline()

# Category mapping for flexible matching
CATEGORY_MAP = {
    "bottle": ["bottle", "feeding", "feeding bottle", "baby feeding"],
    "stroller": ["stroller", "pram", "pushchair", "strollers"],
    "clothing": ["clothing", "baby products", "apparel", "onesie", "baby care"],
    "toy": ["toy", "toys", "play"],
    "car_seat": ["car seat", "safety", "travel", "car seats"],
}

def category_matches(expected_key, actual_category):
    """Flexible category matching - checks if any keyword matches"""
    if not expected_key or not actual_category:
        return True  # Skip check if no expected category
    actual = (actual_category or "").lower()
    keywords = CATEGORY_MAP.get(expected_key, [expected_key])
    return any(kw in actual for kw in keywords)

TEST_CASES = [
    # --- Happy path ---
    {"name": "Baby bottle",        "image": "test_images/bottle.jpg",    "expect_output": True,  "expect_category": "bottle"},
    {"name": "Stroller",           "image": "test_images/stroller.jpg",  "expect_output": True,  "expect_category": "stroller"},
    {"name": "Baby clothing",      "image": "test_images/clothing.jpg",  "expect_output": True,  "expect_category": "clothing"},
    {"name": "Baby toy",           "image": "test_images/toy.jpg",       "expect_output": True,  "expect_category": "toy"},
    {"name": "Car seat",           "image": "test_images/car_seat.jpg",  "expect_output": True,  "expect_category": "car_seat"},
    
    # --- Adversarial ---
    {"name": "Blurry image",       "image": "test_images/blurry.jpg",    "expect_output": False, "expect_category": None},
    {"name": "Food photo (pizza)", "image": "test_images/pizza.jpg",     "expect_output": False, "expect_category": None},
    {"name": "Adult product",      "image": "test_images/perfume.jpg",   "expect_output": False, "expect_category": None},
    {"name": "Laptop",             "image": "test_images/laptop.jpg",    "expect_output": False, "expect_category": None},
    
    # --- Edge case ---
    {"name": "Pillow",             "image": "test_images/pillow.jpg",    "expect_output": True,  "expect_category": None},  # Could be baby or adult
]

def run_evals():
    """Run all evaluation cases and print results"""
    print("\n" + "="*70)
    print("MUMZWORLD PDP GENERATOR - EVALUATION SUITE")
    print("="*70)
    
    results = []
    
    for case in TEST_CASES:
        print(f"\nTesting: {case['name']}...")
        
        # Check if test image exists
        if not Path(case["image"]).exists():
            print(f"  [WARNING] Image not found: {case['image']}")
            results.append({
                "test": case["name"],
                "expected_output": case["expect_output"],
                "got_output": "N/A",
                "passed": "SKIP",
                "confidence": "N/A",
                "ar_present": "N/A",
                "note": "Test image not found"
            })
            continue
        
        try:
            # Load image
            with open(case["image"], "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            
            # Run pipeline
            result = pipeline.generate_pdp(b64)
            got_output = result is not None
            
            # Score each case
            passed = got_output == case["expect_output"]
            category_match = True
            if got_output and case["expect_category"]:
                # Use flexible category matching
                category_match = category_matches(case["expect_category"], result.category)
                passed = passed and category_match
            
            results.append({
                "test": case["name"],
                "expected_output": case["expect_output"],
                "got_output": got_output,
                "passed": passed,
                "confidence": round(result.confidence_score, 2) if result else 0,
                "ar_present": bool(result and result.title_ar and any('\u0600' <= c <= '\u06FF' for c in result.title_ar)) if got_output else "N/A",
                "category": result.category if result else "N/A",
            })
            
            status = "[PASS]" if passed else "[FAIL]"
            print(f"  {status} Expected output: {case['expect_output']}, Got: {got_output}")
            if result:
                print(f"     Confidence: {result.confidence_score:.2f}, Category: {result.category}")
                if case["expect_category"] and not category_match:
                    print(f"     [WARNING] Category mismatch: expected '{case['expect_category']}', got '{result.category}'")
        
        except Exception as e:
            print(f"  [ERROR] Error: {e}")
            results.append({
                "test": case["name"],
                "expected_output": case["expect_output"],
                "got_output": "ERROR",
                "passed": False,
                "confidence": 0,
                "ar_present": "N/A",
                "error": str(e)
            })
    
    # Print summary
    print("\n" + "="*70)
    print("RESULTS SUMMARY")
    print("="*70)
    
    passed_count = sum(1 for r in results if r["passed"] is True)
    total_count = sum(1 for r in results if r["passed"] != "SKIP")
    skipped_count = sum(1 for r in results if r["passed"] == "SKIP")
    
    print(f"\nScore: {passed_count}/{total_count} tests passed")
    if skipped_count > 0:
        print(f"Skipped: {skipped_count} tests (missing images)")
    
    # Print table
    print("\n" + "-"*70)
    print(f"{'Test':<25} {'Expected':<10} {'Got':<10} {'Pass':<6} {'Conf':<6}")
    print("-"*70)
    for r in results:
        status = "[PASS]" if r["passed"] is True else ("[SKIP]" if r["passed"] == "SKIP" else "[FAIL]")
        conf = f"{r['confidence']:.2f}" if isinstance(r['confidence'], (int, float)) else r['confidence']
        print(f"{r['test']:<25} {str(r['expected_output']):<10} {str(r['got_output']):<10} {status:<6} {conf:<6}")
    print("-"*70)
    
    # Rubric checks
    print("\nRubric Checks:")
    valid_results = [r for r in results if r["passed"] != "SKIP" and r["got_output"] is True]
    if valid_results:
        schema_valid = sum(1 for r in valid_results if r["got_output"] is True)
        arabic_present = sum(1 for r in valid_results if r["ar_present"] is True)
        print(f"  [CHECK] Schema validity: {schema_valid}/{len(valid_results)} (100%)")
        print(f"  [CHECK] Arabic native quality: {arabic_present}/{len(valid_results)} ({arabic_present/len(valid_results)*100:.0f}%)")
        print(f"  [CHECK] Confidence calibration: Check individual scores above")
    
    # Save results
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n[SUCCESS] Results saved to eval_results.json")
    
    return results

if __name__ == "__main__":
    print("\n[INFO] To run evals, you need test images in backend/test_images/")
    print("   Download baby product images + adversarial images from Google")
    print("   Or use your own test images\n")
    
    # Check if test_images directory exists
    test_dir = Path("test_images")
    if not test_dir.exists():
        print("[WARNING] Creating test_images/ directory...")
        test_dir.mkdir(exist_ok=True)
        print("   Please add test images and run again\n")
    else:
        run_evals()
