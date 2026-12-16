"""
shop_profiles.py — Keyword-driven shop type detection and domain configuration.

Detects the owner's business type from the `shopname_keyword` (e.g. `sharma_tailor`,
`royal_jwellery`, `modern_paint`, `patel_boutik`, `abc_xerox`, or any brand name)
and adapts the UI labels, placeholders, Geniffy memory cues, and risk rules.
"""

from __future__ import annotations

import re
from typing import Any

# Ordered from most specific keywords to broader keywords ("store" / brand fallback)
SHOP_PROFILES: dict[str, dict[str, Any]] = {
    "tailor_boutique": {
        "key": "tailor_boutique",
        "label": "Tailor & Boutique",
        "tagline": "Fitting Preferences, Advance Credit & Fabric Supplier Memory",
        "badge_color": "#a855f7",
        "tab1_title": "1. Customer Credit & Fitting",
        "tab2_title": "2. Fabric & Mill PO Guard",
        "credit_heading": "Evaluate Stitching / Boutique Credit",
        "credit_subtitle": "Recalls past advance delays, measurements & style preferences before accepting orders.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Ananya",
        "amount_label": "Pending / Credit (₹)",
        "items_label": "Garment / Service",
        "items_placeholder": "e.g., Bridal blouse, 4m silk",
        "credit_btn": "Check Customer History",
        "credit_log_heading": "Record Fitting / Payment Outcome",
        "credit_log_subtitle": "Save payment reliability, fit quirks, or fabric preferences to Geniffy.",
        "credit_log_placeholder": "e.g., Cleared ₹2,000 balance 14 days late. Prefers slim-fit collar & cotton lining.",
        "sup_heading": "Check & Draft Fabric / Karigar PO",
        "sup_subtitle": "Recalls shade mismatches, fabric defects, or day-of-week mill delays.",
        "sup_label": "Mill / Karigar Name",
        "sup_placeholder": "e.g., Surat Silk Mills",
        "sup_item_label": "Fabric / Material",
        "sup_item_placeholder": "e.g., Raw Silk 20m",
        "sup_qty_default": "20 meters",
        "sup_log_placeholder": "e.g., Tuesday silk roll had shade mismatch and 1m short length.",
        "memory_question": "What do you remember about customer measurements, style preferences, advances, and fabric suppliers?",
        "preference_keywords": ["prefer", "fit", "collar", "lining", "fabric", "size", "sleeve", "pattern", "color", "shade"],
        "supplier_risk_keywords": ["short", "shade", "mismatch", "torn", "stain", "defective", "delayed", "late", "shrink"],
    },
    "paint": {
        "key": "paint",
        "label": "Paint & Hardware",
        "tagline": "Contractor Credit & Shade Batch Memory",
        "badge_color": "#f97316",
        "tab1_title": "1. Contractor Credit Check",
        "tab2_title": "2. Paint Depot PO Guard",
        "credit_heading": "Evaluate Painter / Contractor Credit",
        "credit_subtitle": "Recalls contractor payment delays & preferred paint brands/finishes.",
        "customer_label": "Contractor / Customer Name",
        "customer_placeholder": "e.g., Raju Contractor",
        "amount_label": "Credit Amount (₹)",
        "items_label": "Paint / Items",
        "items_placeholder": "e.g., 20L Apex Exterior, primer",
        "credit_btn": "Run Credit Check",
        "credit_log_heading": "Record Contractor Payment & Shade Note",
        "credit_log_subtitle": "Log payment dates and preferred primer/emulsion brands for counter staff.",
        "credit_log_placeholder": "e.g., Cleared ₹4,500 bill 15 days late. Only buys Asian Paints matte finish.",
        "sup_heading": "Check & Draft Paint Depot PO",
        "sup_subtitle": "Recalls dented tins, wrong tint batches, or delayed depot deliveries.",
        "sup_label": "Depot / Distributor",
        "sup_placeholder": "e.g., Berger Depot",
        "sup_item_label": "Paint / Shade",
        "sup_item_placeholder": "e.g., WeatherCoat 20L White",
        "sup_qty_default": "12 buckets",
        "sup_log_placeholder": "e.g., Tuesday delivery had 2 dented lids and clumped primer.",
        "memory_question": "What do you remember about contractor credit, preferred paint brands, and depot delivery issues?",
        "preference_keywords": ["prefer", "brand", "matte", "gloss", "asian paints", "berger", "primer", "shade", "finish"],
        "supplier_risk_keywords": ["dented", "leaking", "clumped", "wrong shade", "expired", "short", "damaged", "late"],
    },
    "jewellery": {
        "key": "jewellery",
        "label": "Jewellery & Goldsmith",
        "tagline": "Making-Charge Credit & Karigar Purity Guard",
        "badge_color": "#eab308",
        "tab1_title": "1. Customer Balance Check",
        "tab2_title": "2. Karigar & Bullion Guard",
        "credit_heading": "Evaluate Jewellery Credit / Balance",
        "credit_subtitle": "Recalls customer settlement history, hallmark preferences & repair notes.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Mrs. Sen",
        "amount_label": "Balance Credit (₹)",
        "items_label": "Ornament / Service",
        "items_placeholder": "e.g., 22K bangle polish & making",
        "credit_btn": "Check Customer History",
        "credit_log_heading": "Record Settlement & Design Preference",
        "credit_log_subtitle": "Save payment reliability and carat/design preferences to Geniffy.",
        "credit_log_placeholder": "e.g., Cleared ₹5,000 making balance 12 days late. Prefers 22K antique finish.",
        "sup_heading": "Check & Draft Karigar / Bullion Order",
        "sup_subtitle": "Recalls hallmark delays, clasp defects, or weight discrepancies.",
        "sup_label": "Karigar / Wholesaler",
        "sup_placeholder": "e.g., Zaveri Karigar",
        "sup_item_label": "Item / Purity",
        "sup_item_placeholder": "e.g., 22K Gold Chain 18g",
        "sup_qty_default": "5 pieces",
        "sup_log_placeholder": "e.g., Tuesday lot had weak clasp solder and 2-day hallmark delay.",
        "memory_question": "What do you remember about customer balances, purity/design preferences, and karigar quality?",
        "preference_keywords": ["prefer", "22k", "18k", "hallmark", "antique", "rose gold", "design", "size"],
        "supplier_risk_keywords": ["defect", "clasp", "purity", "tarnish", "short", "weight", "delay", "late"],
    },
    "cafe_confectionery": {
        "key": "cafe_confectionery",
        "label": "Cafe & Confectionery",
        "tagline": "Regular Tab Credit & Fresh Supply Guard",
        "badge_color": "#d97706",
        "tab1_title": "1. Regular Tab & Bulk Check",
        "tab2_title": "2. Bakery & Roaster PO Guard",
        "credit_heading": "Evaluate Tab / Catering Credit",
        "credit_subtitle": "Recalls corporate/regular tab settlements and dietary/roast preferences.",
        "customer_label": "Customer / Office Name",
        "customer_placeholder": "e.g., TechPark Office",
        "amount_label": "Tab Amount (₹)",
        "items_label": "Order Items",
        "items_placeholder": "e.g., 20 pastries, cold brew",
        "credit_btn": "Check Tab History",
        "credit_log_heading": "Record Tab Payment & Taste Preference",
        "credit_log_subtitle": "Log payment reliability, allergies, or preferred roast/sweetness.",
        "credit_log_placeholder": "e.g., Paid ₹2,400 catering tab 10 days late. Prefers oat milk & sugar-free brownies.",
        "sup_heading": "Check & Draft Ingredient PO",
        "sup_subtitle": "Recalls stale dairy, late morning drops, or damaged pastry boxes.",
        "sup_label": "Roaster / Dairy Supplier",
        "sup_placeholder": "e.g., BlueBean Roasters",
        "sup_item_label": "Ingredient / Item",
        "sup_item_placeholder": "e.g., Arabica Beans 5kg",
        "sup_qty_default": "10 kg",
        "sup_log_placeholder": "e.g., Tuesday milk crates arrived warm and 2 pastry boxes were crushed.",
        "memory_question": "What do you remember about customer tabs, dietary/roast preferences, and ingredient suppliers?",
        "preference_keywords": ["prefer", "oat", "sugar-free", "eggless", "roast", "decaf", "allergy", "flavour"],
        "supplier_risk_keywords": ["stale", "sour", "warm", "crushed", "expired", "short", "late", "spoiled"],
    },
    "furniture_bedding": {
        "key": "furniture_bedding",
        "label": "Furniture & Bedding House",
        "tagline": "Custom Order Credit & Transit Quality Guard",
        "badge_color": "#0ea5e9",
        "tab1_title": "1. Order Balance Check",
        "tab2_title": "2. Mill & Timber PO Guard",
        "credit_heading": "Evaluate Customer Balance / EMI Credit",
        "credit_subtitle": "Recalls installment delays and wood/fabric/mattress firmness preferences.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Verma Family",
        "amount_label": "Credit Balance (₹)",
        "items_label": "Furniture / Bedding",
        "items_placeholder": "e.g., King orthopedic mattress, bedsheets",
        "credit_btn": "Run Balance Check",
        "credit_log_heading": "Record Balance Settlement & Preference",
        "credit_log_subtitle": "Save payment track record and preferred material/size.",
        "credit_log_placeholder": "e.g., Cleared ₹6,000 balance 14 days late. Prefers 100% cotton 300TC bedsheets.",
        "sup_heading": "Check & Draft Manufacturer PO",
        "sup_subtitle": "Recalls transit scratches, damp foam, or missing hardware.",
        "sup_label": "Manufacturer / Mill",
        "sup_placeholder": "e.g., Panipat Looms",
        "sup_item_label": "Item / Spec",
        "sup_item_placeholder": "e.g., Orthopedic Mattress 6-inch",
        "sup_qty_default": "6 units",
        "sup_log_placeholder": "e.g., Tuesday truck had 2 damp mattress covers and missing sofa legs.",
        "memory_question": "What do you remember about customer balances, size/material preferences, and furniture/bedding suppliers?",
        "preference_keywords": ["prefer", "cotton", "teak", "orthopedic", "firm", "king", "queen", "300tc", "finish"],
        "supplier_risk_keywords": ["scratch", "damp", "wet", "missing", "broken", "termite", "torn", "short", "late"],
    },
    "books_print_cyber": {
        "key": "books_print_cyber",
        "label": "Bookshop, Stationery & Xerox",
        "tagline": "Account Credit & Paper / Publisher Guard",
        "badge_color": "#3b82f6",
        "tab1_title": "1. Account Credit Check",
        "tab2_title": "2. Paper & Publisher PO Guard",
        "credit_heading": "Evaluate Student / Office Credit",
        "credit_subtitle": "Recalls unpaid print/book tabs and preferred paper GSM or binding styles.",
        "customer_label": "Student / Office Name",
        "customer_placeholder": "e.g., Rahul (CS Dept)",
        "amount_label": "Credit Amount (₹)",
        "items_label": "Books / Print Job",
        "items_placeholder": "e.g., 400pg spiral bind, A4 reams",
        "credit_btn": "Check Account History",
        "credit_log_heading": "Record Tab Settlement & Print Preference",
        "credit_log_subtitle": "Log repayment history and preferred paper/edition notes.",
        "credit_log_placeholder": "e.g., Paid ₹1,800 xerox tab 18 days late. Prefers 80GSM double-sided spiral bind.",
        "sup_heading": "Check & Draft Paper / Publisher PO",
        "sup_subtitle": "Recalls damp reams, misprinted batches, or fake toner cartridges.",
        "sup_label": "Distributor / Publisher",
        "sup_placeholder": "e.g., JK Paper Agency",
        "sup_item_label": "Stock Item",
        "sup_item_placeholder": "e.g., A4 75GSM Copier Reams",
        "sup_qty_default": "20 boxes",
        "sup_log_placeholder": "e.g., Tuesday paper boxes arrived damp and toner cartridge leaked.",
        "memory_question": "What do you remember about student/office tabs, binding/book preferences, and paper suppliers?",
        "preference_keywords": ["prefer", "gsm", "spiral", "hardcover", "edition", "double-sided", "color", "toner"],
        "supplier_risk_keywords": ["damp", "wet", "jammed", "leaked", "misprint", "fake", "short", "damaged", "late"],
    },
    "telecom": {
        "key": "telecom",
        "label": "Telecom & Mobile Store",
        "tagline": "Device / Recharge Credit & Distributor Guard",
        "badge_color": "#06b6d4",
        "tab1_title": "1. Device & Recharge Credit",
        "tab2_title": "2. Handset & Accessory PO Guard",
        "credit_heading": "Evaluate Customer Telecom Credit",
        "credit_subtitle": "Recalls recharge/accessory dues and preferred carrier/device models.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Vikram",
        "amount_label": "Credit Amount (₹)",
        "items_label": "Device / Plan",
        "items_placeholder": "e.g., 5G recharge, fast charger",
        "credit_btn": "Run Credit Check",
        "credit_log_heading": "Record Payment & Carrier Preference",
        "credit_log_subtitle": "Save payment reliability and carrier/accessory preferences.",
        "credit_log_placeholder": "e.g., Cleared ₹1,500 accessory credit 12 days late. Prefers Jio 5G & Type-C PD.",
        "sup_heading": "Check & Draft Telecom Distributor PO",
        "sup_subtitle": "Recalls DOA cables, unsealed boxes, or delayed warranty replacements.",
        "sup_label": "Distributor Name",
        "sup_placeholder": "e.g., Metro Telecom",
        "sup_item_label": "Accessory / Model",
        "sup_item_placeholder": "e.g., 20W Type-C Adapters",
        "sup_qty_default": "25 units",
        "sup_log_placeholder": "e.g., Tuesday shipment had 4 defective chargers and broken seals.",
        "memory_question": "What do you remember about customer recharge/device credit, carrier preferences, and distributors?",
        "preference_keywords": ["prefer", "jio", "airtel", "5g", "type-c", "android", "iphone", "brand"],
        "supplier_risk_keywords": ["defective", "doa", "broken", "unsealed", "fake", "short", "damaged", "late"],
    },
    "toys": {
        "key": "toys",
        "label": "Toy Shop",
        "tagline": "Gift / Bulk Order Credit & Toy Safety Guard",
        "badge_color": "#ec4899",
        "tab1_title": "1. Gift & Bulk Credit Check",
        "tab2_title": "2. Toy Distributor PO Guard",
        "credit_heading": "Evaluate Toy Order Credit",
        "credit_subtitle": "Recalls party/school order settlements and age-group/brand preferences.",
        "customer_label": "Customer / School Name",
        "customer_placeholder": "e.g., LittleStars Playschool",
        "amount_label": "Credit Amount (₹)",
        "items_label": "Toys / Games",
        "items_placeholder": "e.g., Building blocks, RC car",
        "credit_btn": "Run Credit Check",
        "credit_log_heading": "Record Payment & Toy Preference",
        "credit_log_subtitle": "Log payment history and preferred educational/safe toy brands.",
        "credit_log_placeholder": "e.g., Cleared ₹3,000 return-gift bill 14 days late. Prefers wooden STEM toys.",
        "sup_heading": "Check & Draft Toy Distributor PO",
        "sup_subtitle": "Recalls missing pieces, broken battery covers, or crushed gift boxes.",
        "sup_label": "Toy Wholesaler",
        "sup_placeholder": "e.g., FunCraft Distributors",
        "sup_item_label": "Toy Line",
        "sup_item_placeholder": "e.g., Magnetic Tiles Set",
        "sup_qty_default": "15 boxes",
        "sup_log_placeholder": "e.g., Tuesday carton had 3 crushed boxes and missing AA battery doors.",
        "memory_question": "What do you remember about customer orders, toy safety/brand preferences, and toy wholesalers?",
        "preference_keywords": ["prefer", "wooden", "stem", "lego", "age", "non-toxic", "brand"],
        "supplier_risk_keywords": ["crushed", "missing", "broken", "defective", "short", "damaged", "late"],
    },
    "wholesaler": {
        "key": "wholesaler",
        "label": "Wholesale & Distribution",
        "tagline": "Retailer Trade Credit & Mill Dispatch Guard",
        "badge_color": "#14b8a6",
        "tab1_title": "1. Retailer Trade Credit",
        "tab2_title": "2. Factory / Mill Dispatch Guard",
        "credit_heading": "Evaluate Retailer Trade Credit",
        "credit_subtitle": "Recalls retailer invoice delays, cheque bounces & SKU preferences.",
        "customer_label": "Retailer / Party Name",
        "customer_placeholder": "e.g., Gupta Traders",
        "amount_label": "Invoice Credit (₹)",
        "items_label": "Bulk SKUs",
        "items_placeholder": "e.g., 50 cartons oil, pulses",
        "credit_btn": "Evaluate Trade Credit",
        "credit_log_heading": "Record Invoice Settlement & SKU Note",
        "credit_log_subtitle": "Save retailer payment track record and preferred pack sizes.",
        "credit_log_placeholder": "e.g., Cleared ₹25,000 invoice 16 days late. Only takes 15L tin packs.",
        "sup_heading": "Check & Draft Factory / Mill PO",
        "sup_subtitle": "Recalls short-weight pallets, damaged cartons, or carrier delays.",
        "sup_label": "Factory / Mill",
        "sup_placeholder": "e.g., AgroMill Depot",
        "sup_item_label": "Bulk Commodity",
        "sup_item_placeholder": "e.g., Refined Oil 15L Tins",
        "sup_qty_default": "40 tins",
        "sup_log_placeholder": "e.g., Tuesday dispatch was 3 tins short and 2 had leaky seams.",
        "memory_question": "What do you remember about retailer trade credit, pack preferences, and factory dispatches?",
        "preference_keywords": ["prefer", "pack", "tin", "carton", "brand", "only takes", "sku"],
        "supplier_risk_keywords": ["short", "leaky", "damaged", "missing", "spoiled", "expired", "late"],
    },
    "grocery": {
        "key": "grocery",
        "label": "Kirana, Grocery & Fresh Mart",
        "tagline": "Counter Credit (Udhaar) & Supplier Memory",
        "badge_color": "#12b07c",
        "tab1_title": "1. Credit Check (Udhaar)",
        "tab2_title": "2. Supplier PO Guard",
        "credit_heading": "Evaluate Customer Credit Request",
        "credit_subtitle": "Recalls past repayment & brand preferences from Geniffy before approving.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Ramesh",
        "amount_label": "Amount (₹)",
        "items_label": "Items / Note",
        "items_placeholder": "e.g., 10kg rice, fresh vegetables, oil",
        "credit_btn": "Run Credit Check",
        "credit_log_heading": "Record Customer Outcome (Save to Geniffy)",
        "credit_log_subtitle": "Log real repayment outcomes or brand preferences for counter staff.",
        "credit_log_placeholder": "e.g., Cleared ₹2,000 bill 14 days late. Only buys India Gate Basmati.",
        "sup_heading": "Check & Draft Supplier Purchase Order",
        "sup_subtitle": "Recalls past short-weights, spoilage, or day-of-week issues before ordering.",
        "sup_label": "Supplier Name",
        "sup_placeholder": "e.g., Gupta Wholesale",
        "sup_item_label": "Item",
        "sup_item_placeholder": "e.g., Basmati Rice 25kg",
        "sup_qty_default": "10 bags",
        "sup_log_placeholder": "e.g., Tuesday rice delivery was 2kg short per bag and 1 bag was wet.",
        "memory_question": "What do you remember about customers, credit history, brand preferences, and suppliers?",
        "preference_keywords": ["prefer", "brand", "only buys", "always takes", "likes", "fresh", "organic"],
        "supplier_risk_keywords": ["short", "missing", "spoiled", "damaged", "late", "expired", "wet", "broken", "less weight", "rotten"],
    },
    "brand_store": {
        "key": "brand_store",
        "label": "Brand & Retail Store",
        "tagline": "Customer Credit & Vendor Quality Memory",
        "badge_color": "#10b981",
        "tab1_title": "1. Customer Credit Check",
        "tab2_title": "2. Vendor PO Guard",
        "credit_heading": "Evaluate Customer Credit Request",
        "credit_subtitle": "Recalls past payment reliability & customer preferences before approving.",
        "customer_label": "Customer Name",
        "customer_placeholder": "e.g., Priya",
        "amount_label": "Amount (₹)",
        "items_label": "Items / SKU",
        "items_placeholder": "e.g., Signature collection item",
        "credit_btn": "Run Credit Check",
        "credit_log_heading": "Record Customer Outcome (Save to Geniffy)",
        "credit_log_subtitle": "Log payment outcomes and customer preferences for store staff.",
        "credit_log_placeholder": "e.g., Cleared ₹3,500 bill 12 days late. Prefers gift-wrapped classic editions.",
        "sup_heading": "Check & Draft Vendor Purchase Order",
        "sup_subtitle": "Recalls past short-shipments, packaging damage, or delivery delays.",
        "sup_label": "Vendor / Distributor",
        "sup_placeholder": "e.g., Prime Distributors",
        "sup_item_label": "Product / SKU",
        "sup_item_placeholder": "e.g., Flagship Stock Box",
        "sup_qty_default": "10 units",
        "sup_log_placeholder": "e.g., Tuesday shipment arrived with crushed cartons and 2 missing units.",
        "memory_question": "What do you remember about customer credit, VIP preferences, and vendor deliveries?",
        "preference_keywords": ["prefer", "brand", "only buys", "always takes", "likes", "size", "edition"],
        "supplier_risk_keywords": ["short", "missing", "damaged", "defective", "late", "crushed", "expired"],
    },
}

# Exact keyword -> profile mapping (longest/most specific keywords matched first)
KEYWORD_MAP: list[tuple[str, str]] = [
    ("departmentstore", "grocery"),
    ("beddinghouse", "furniture_bedding"),
    ("confectionery", "cafe_confectionery"),
    ("supermarket", "grocery"),
    ("wholesaler", "wholesaler"),
    ("stationery", "books_print_cyber"),
    ("cybercafe", "books_print_cyber"),
    ("furniture", "furniture_bedding"),
    ("vegetable", "grocery"),
    ("boutique", "tailor_boutique"),
    ("jwellery", "jewellery"),
    ("jeweler", "jewellery"),
    ("bookshop", "books_print_cyber"),
    ("grocerry", "grocery"),
    ("grocery", "grocery"),
    ("bedding", "furniture_bedding"),
    ("telecom", "telecom"),
    ("toyshop", "toys"),
    ("boutiq", "tailor_boutique"),
    ("boutik", "tailor_boutique"),
    ("bootik", "tailor_boutique"),
    ("tailor", "tailor_boutique"),
    ("paint", "paint"),
    ("dress", "tailor_boutique"),
    ("xerox", "books_print_cyber"),
    ("kiosk", "grocery"),
    ("cafe", "cafe_confectionery"),
    ("toys", "toys"),
    ("store", "brand_store"),
]


def _format_shop_title(shop_id: str) -> str:
    parts = [p for p in re.split(r"[_\-\s]+", shop_id.strip()) if p]
    if not parts:
        return "KiranaGuard"
    return " ".join(p.capitalize() for p in parts)


def detect_shop_profile(shop_id: str) -> dict[str, Any]:
    """
    Detect the shop category from `shop_id` using the 30 supported keywords
    (including typos like `grocerry`, `jwellery`, `boutiq`/`boutik`/`bootik`,
    plus any custom brand name fallback).
    """
    raw = (shop_id or "").strip().lower()
    compact = re.sub(r"[^a-z0-9]+", "", raw)
    tokens = [t for t in re.split(r"[^a-z0-9]+", raw) if t]

    matched_keyword = None
    profile_key = "brand_store"

    for kw, pkey in KEYWORD_MAP:
        if kw in tokens or kw in compact:
            matched_keyword = kw
            profile_key = pkey
            break

    base = dict(SHOP_PROFILES[profile_key])
    display_name = _format_shop_title(shop_id)

    # Sub-customize label slightly for exact sub-keywords so it feels spot-on
    if matched_keyword == "vegetable":
        base["label"] = "Fresh Vegetable & Produce Shop"
    elif matched_keyword == "departmentstore":
        base["label"] = "Department Store"
    elif matched_keyword == "supermarket":
        base["label"] = "Supermarket"
    elif matched_keyword == "kiosk":
        base["label"] = "Kiosk & Mini Mart"
    elif matched_keyword == "confectionery":
        base["label"] = "Confectionery & Sweet Shop"
    elif matched_keyword == "cafe":
        base["label"] = "Cafe & Coffee Counter"
    elif matched_keyword in ("bedding", "beddinghouse"):
        base["label"] = "Bedding House"
    elif matched_keyword == "furniture":
        base["label"] = "Furniture Showroom"
    elif matched_keyword in ("boutique", "boutiq", "boutik", "bootik"):
        base["label"] = "Boutique & Designer Studio"
    elif matched_keyword == "dress":
        base["label"] = "Dress & Apparel Shop"
    elif matched_keyword == "tailor":
        base["label"] = "Tailor Shop"
    elif matched_keyword == "xerox":
        base["label"] = "Xerox & Print Center"
    elif matched_keyword == "cybercafe":
        base["label"] = "Cyber Cafe & Print Center"
    elif matched_keyword == "bookshop":
        base["label"] = "Bookshop & Stationery"
    elif matched_keyword == "stationery":
        base["label"] = "Stationery Shop"
    elif matched_keyword is None:
        base["label"] = f"{display_name} (Brand Store)"

    base["matched_keyword"] = matched_keyword or "brand"
    base["display_name"] = display_name
    base["shop_id"] = shop_id
    return base
