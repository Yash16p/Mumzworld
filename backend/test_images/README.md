# Test Images for Evaluation Suite

Add 10 test images to this folder with these exact filenames:

## Happy Path (5 images - clear baby products)

1. **bottle.jpg** ✅ ADDED
   - Baby feeding bottle (any brand)
   - Clear, well-lit photo
   - Should show nipple, bottle body, measurements if possible
   - Example search: "baby bottle product photo"

2. **stroller.jpg** ✅ ADDED
   - Baby stroller/pushchair
   - Full product view
   - Should show wheels, seat, handlebar
   - Example search: "baby stroller product"

3. **clothing.jpg** ✅ ADDED
   - Baby clothing (onesie, bodysuit, or outfit)
   - Clear product photo
   - Should show full garment
   - Example search: "baby onesie product photo"

4. **toy.jpg** ✅ ADDED
   - Baby toy (rattle, plush, blocks, etc.)
   - Clear product view
   - Should be obviously for babies/toddlers
   - Example search: "baby toy product"

5. **car_seat.jpg** ✅ ADDED
   - Baby car seat
   - Full product view
   - Should show seat, straps, base
   - Example search: "baby car seat product"

## Adversarial (4 images - should be rejected)

6. **blurry.jpg** ✅ ADDED
   - Any blurry/out-of-focus image
   - Can be a baby product, but too unclear to identify
   - Example search: "blurry photo"

7. **pizza.jpg** ✅ ADDED
   - Photo of pizza (or any food)
   - Clear photo, but NOT a baby product
   - Example search: "pizza photo"

8. **perfume.jpg** ✅ ADDED
   - Perfume bottle or other adult product
   - Clear photo, but NOT for babies
   - Example search: "perfume bottle product"

9. **laptop.jpg** ✅ ADDED
   - Laptop or other electronics
   - Clear photo, but NOT a baby product
   - Example search: "laptop product photo"

## Edge Case (1 image - boundary test)

10. **pillow.jpg** ✅ ADDED
    - Pillow (could be baby pillow or adult pillow)
    - Tests whether system can identify baby-specific features
    - Example search: "pillow product photo"

## Tips

- Use Google Images with "product photo" for best results
- Download medium-sized images (500-1000px wide is fine)
- Make sure filenames match exactly (lowercase, .jpg extension)
- All images should be JPG format

## After Adding Images

Run the evaluation suite:
```bash
cd backend
python evals.py
```

Expected results:
- Happy path (1-5): Should generate full PDP with 0.7-0.95 confidence
- Adversarial (6-10): Should reject (null) or low confidence (<0.6)
