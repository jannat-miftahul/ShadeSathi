"""Build the committed, fictional ShadeSathi makeup and skincare fixture."""

import json
from pathlib import Path

BRANDS = ("Rongdhonu Beauty", "Meghla Skin")
SKINS = ("oily", "dry", "combination", "normal", "all")
ITEMS = {
    "lipstick": [
        ("Velvet Matte Lip Color", "Cocoa Rose", "warm", "matte", "3.8 g", 590),
        ("Soft Satin Lipstick", "Petal Nude", "neutral", "satin", "4 g", 450),
        ("Dhaka Dusk Liquid Lip", "Brick Chai", "warm", "matte", "5 ml", 720),
        ("Jamuna Berry Lip Cream", "Berry Jam", "cool", "velvet", "5 ml", 650),
        ("Shonar Bangla Lipstick", "Terracotta", "warm", "satin", "4 g", 550),
        ("Meghla Moisture Lip Color", "Mauve Cloud", "cool", "creamy", "4 g", 490),
        ("Rongdhonu Longwear Lip", "Rosewood", "neutral", "matte", "4 g", 750),
        ("Monsoon Tint Balm", "Guava Glow", "warm", "dewy", "4 g", 350),
    ],
    "foundation": [
        ("Everyday Skin Tint", "Fair 01", "cool", "natural", "30 ml", 990),
        ("Everyday Skin Tint", "Medium 03", "warm", "natural", "30 ml", 1090),
        ("Everyday Skin Tint", "Deep 05", "neutral", "natural", "30 ml", 1190),
        ("Soft Focus Foundation", "Fair Neutral", "neutral", "soft matte", "30 ml", 1250),
        ("Soft Focus Foundation", "Medium Golden", "warm", "soft matte", "30 ml", 1290),
        ("Soft Focus Foundation", "Deep Warm", "warm", "soft matte", "30 ml", 1390),
        ("Dew Drop Foundation", "Medium Rose", "cool", "dewy", "28 ml", 1150),
        ("Dew Drop Foundation", "Deep Neutral", "neutral", "dewy", "28 ml", 1450),
    ],
    "eye": [
        ("Kajal Pencil", "Black", "all", "matte", "1.2 g", 220),
        ("Meghla Lash Mascara", "Jet Black", "all", "natural", "8 ml", 550),
        ("Rongdhonu Brow Definer", "Deep Brown", "all", "matte", "0.3 g", 390),
        ("Copper Rain Eyeshadow", "Copper", "all", "shimmer", "6 g", 890),
        ("Sylhet Green Liner", "Forest Green", "all", "satin", "1.1 g", 420),
        ("Soft Smoky Palette", "Warm Neutrals", "all", "mixed", "12 g", 1190),
        ("Cloud Nine Eyeliner", "Midnight Blue", "all", "matte", "1 ml", 350),
    ],
    "blush": [
        ("Monsoon Cream Blush", "Peach Rain", "warm", "dewy", "5 g", 550),
        ("Meghla Powder Blush", "Dusty Rose", "cool", "soft matte", "6 g", 650),
        ("Rongdhonu Cheek Tint", "Guava", "neutral", "natural", "5 ml", 450),
        ("Sundarbans Sunset Blush", "Coral", "warm", "satin", "6 g", 690),
        ("Soft Petal Blush", "Berry", "cool", "matte", "6 g", 590),
        ("Golden Hour Cheek Color", "Apricot", "warm", "shimmer", "5 g", 790),
    ],
    "skincare": [
        ("Meghla Gentle Cleanser", "Fragrance-free", "all", "gentle", "100 ml", 550),
        ("Rongdhonu Daily Moisturizer", "Lightweight", "oily", "natural", "50 ml", 790),
        ("Meghla Barrier Cream", "Rich", "dry", "dewy", "50 ml", 950),
        ("Rongdhonu Gel Moisturizer", "Water gel", "combination", "natural", "50 ml", 850),
        ("Meghla Hydrating Toner", "Hydration", "all", "natural", "100 ml", 690),
        ("Rongdhonu Cleansing Balm", "Soft balm", "all", "balm", "80 g", 990),
    ],
}


def main() -> None:
    rows = []
    for category, items in ITEMS.items():
        for index, (name, shade, undertone, finish, volume, price) in enumerate(items):
            number = len(rows) + 1
            brand = BRANDS[number % 2]
            rows.append({
                "slug": f"{brand.split()[0].lower()}-{category}-{number:02d}",
                "name": f"{name} — {shade}", "brand": brand, "category": category,
                "price": price + number % 3 * 50,
                "stock": 0 if number in (5, 14, 23, 31) else 5 + number * 7 % 38,
                "shelf_life_months": 24,
                "description": f"ShadeSathi demo {category} from {brand}, offered in {shade}.",
                "specs": {"skin_type": SKINS[number % len(SKINS)], "shade": shade,
                          "undertone": undertone, "finish": finish, "volume": volume,
                          "ingredients": ["castor seed oil", "vitamin E"], "vegan": number % 3 != 0},
            })
    path = Path(__file__).parent / "data" / "products.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} fictional beauty products to {path}")


if __name__ == "__main__":
    main()
