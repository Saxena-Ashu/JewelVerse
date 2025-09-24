# Adding Real Jewelry Images

## Required Image Structure

Place your jewelry images in the `static/images/jewelry/` directory with these exact filenames:

### Rings:
- `ring1.png` - Main product image
- `ring1_overlay.png` - AR overlay version (transparent background)
- `ring2.png` - Main product image  
- `ring2_overlay.png` - AR overlay version (transparent background)

### Necklaces:
- `necklace1.png` - Main product image
- `necklace1_overlay.png` - AR overlay version
- `necklace2.png` - Main product image
- `necklace2_overlay.png` - AR overlay version

### Earrings:
- `earring1.png` - Main product image
- `earring1_overlay.png` - AR overlay version
- `earring2.png` - Main product image
- `earring2_overlay.png` - AR overlay version

### Bracelets:
- `bracelet1.png` - Main product image
- `bracelet1_overlay.png` - AR overlay version
- `bracelet2.png` - Main product image
- `bracelet2_overlay.png` - AR overlay version

## Image Requirements:

1. **Format**: PNG format (supports transparency for overlays)
2. **Size**: Recommended 300x300 pixels for catalog display
3. **Background**: 
   - Main images: Any background (will be displayed in catalog)
   - Overlay images: Transparent background for AR overlays

## Customizing Jewelry Data:

Edit the `JEWELRY_DATA` dictionary in `app.py` to update:
- Product names
- Prices  
- Add more jewelry items by following the same structure

## Adding More Jewelry:

1. Add new images following the naming convention
2. Update the `JEWELRY_DATA` dictionary in `app.py`
3. The application will automatically display new items

## Image Tips for Best AR Experience:

- Use high-quality, clear images
- For overlay images, remove backgrounds completely
- Ensure jewelry is centered in the image
- Keep consistent lighting across all images