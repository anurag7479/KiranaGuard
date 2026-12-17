"""
i18n.py — Trilingual translations (English, Bengali, Hindi) for KiranaGuard.
"""

from __future__ import annotations

from typing import Any

LANGUAGE_NAMES = {
    "en": "English",
    "bn": "বাংলা (Bengali)",
    "hi": "हिन्दी (Hindi)",
}

UI_TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "sign_in": "Sign In",
        "new_user_signup": "New User Sign Up",
        "gmail_or_username": "Gmail or Username",
        "gmail_address": "Gmail Address",
        "username": "Unique Username",
        "password": "Password",
        "new_password": "New Password (8+ chars)",
        "confirm_password": "Confirm Password",
        "device_label": "Device Label (for multi-device tracking)",
        "sign_in_btn": "Sign In",
        "full_name": "Full Name",
        "shop_name_kw": "Shop Name & Keyword",
        "language_label": "Preferred Language",
        "create_account_btn": "Create Account & Grant Access",
        "smart_memory": "Smart Memory:",
        "active": "Active",
        "paused": "Paused",
        "sign_out": "Sign Out",
        "terms_btn": "Terms & Conditions",
        "tab_memory": "3. What Do You Remember?",
        "tab_access": "4. Access, Devices & Terms",
        "amount": "Amount (₹)",
        "run_check": "Check History",
        "save_credit_outcome": "Save Credit Outcome",
        "delivery_day": "Delivery Day",
        "check_draft_po": "Check & Draft PO",
        "record_delivery": "Record Delivery Outcome (Save to Geniffy)",
        "save_delivery_outcome": "Save Delivery Outcome",
        "refresh": "Refresh",
        "forget_me": "Forget Me (Erase Space)",
        "ask": "Ask",
        "stored_memories": "Stored Memory Items (Correctable)",
        "multi_device_title": "Multi-Device Simultaneous Access",
        "multi_device_desc": "Open any of these links on your phone, tablet, or another computer on the same Wi-Fi and sign in with the same Gmail or username & password.",
        "active_devices": "Active Signed-In Devices",
        "gmail_perm_title": "Gmail Permission Access Control",
        "delete_account_title": "Delete My Account",
        "delete_account_desc": "Deletes your user account, active sessions, and removes your row from the Excel sheet.",
        "delete_account_btn": "Delete Account",
        "why_suggestion": "Why this suggestion",
        "smart_tip": "Smart Counter Tip",
        "remembered_prefs": "Remembered Preferences",
        "geniffy_notes": "Geniffy Notes Recalled",
        "what_to_watch": "What to Watch For",
        "next_step": "Suggested Next Step",
        "qty": "Qty",
        "credit_limit_banner": "AI Credit Limit",
        "requested_bill": "Requested Purchase",
        "approved_ratio": "Limit Ratio",
        "purchase_factor_label": "Purchase Factor",
        "ai_engine_label": "Decision Engine",
        "waiting_credit_hint": "Enter customer, purchase amount & item below — the AI Brain will calculate a tailored Credit Limit.",
    },
    "bn": {
        "sign_in": "সাইন ইন",
        "new_user_signup": "নতুন ব্যবহারকারী নিবন্ধন",
        "gmail_or_username": "জিমেইল বা ইউজারনেম",
        "gmail_address": "জিমেইল ঠিকানা",
        "username": "ইউনিক ইউজারনেম",
        "password": "পাসওয়ার্ড",
        "new_password": "নতুন পাসওয়ার্ড (৮+ অক্ষর)",
        "confirm_password": "পাসওয়ার্ড নিশ্চিত করুন",
        "device_label": "ডিভাইসের নাম (মাল্টি-ডিভাইস ট্র্যাকিং)",
        "sign_in_btn": "সাইন ইন করুন",
        "full_name": "পুরো নাম",
        "shop_name_kw": "দোকানের নাম ও কীওয়ার্ড",
        "language_label": "পছন্দের ভাষা",
        "create_account_btn": "অ্যাকাউন্ট তৈরি ও অ্যাক্সেস দিন",
        "smart_memory": "স্মার্ট মেমোরি:",
        "active": "চালু",
        "paused": "বিরতি",
        "sign_out": "সাইন আউট",
        "terms_btn": "শর্তাবলী",
        "tab_memory": "৩. কী মনে আছে?",
        "tab_access": "৪. অ্যাক্সেস, ডিভাইস ও শর্তাবলী",
        "amount": "টাকার পরিমাণ (₹)",
        "run_check": "ইতিহাস যাচাই করুন",
        "save_credit_outcome": "বাকি/পেমেন্ট তথ্য সেভ করুন",
        "delivery_day": "ডেলিভারির দিন",
        "check_draft_po": "যাচাই ও অর্ডার খসড়া করুন",
        "record_delivery": "ডেলিভারি ফলাফল লিখুন (Geniffy-তে সেভ হবে)",
        "save_delivery_outcome": "ডেলিভারি তথ্য সেভ করুন",
        "refresh": "রিফ্রেশ",
        "forget_me": "সব মেমোরি মুছুন (Forget Me)",
        "ask": "জিজ্ঞাসা করুন",
        "stored_memories": "সংরক্ষিত মেমোরি (সংশোধনযোগ্য)",
        "multi_device_title": "একসাথে একাধিক ডিভাইস অ্যাক্সেস",
        "multi_device_desc": "একই Wi-Fi-তে ফোন, ট্যাব বা অন্য কম্পিউটারে এই লিঙ্ক খুলে একই জিমেইল/ইউজারনেম ও পাসওয়ার্ড দিয়ে লগইন করুন।",
        "active_devices": "সক্রিয় সাইন-ইন ডিভাইস",
        "gmail_perm_title": "জিমেইল অনুমতি নিয়ন্ত্রণ",
        "delete_account_title": "আমার অ্যাকাউন্ট মুছুন",
        "delete_account_desc": "আপনার অ্যাকাউন্ট, সেশন এবং এক্সেল শিট থেকে আপনার তথ্য স্থায়ীভাবে মুছে ফেলবে।",
        "delete_account_btn": "অ্যাকাউন্ট মুছুন",
        "why_suggestion": "কেন এই পরামর্শ",
        "smart_tip": "স্মার্ট কাউন্টার টিপস",
        "remembered_prefs": "মনে রাখা পছন্দসমূহ",
        "geniffy_notes": "Geniffy থেকে প্রাপ্ত নোট",
        "what_to_watch": "কী লক্ষ্য রাখবেন",
        "next_step": "পরবর্তী পদক্ষেপ",
        "qty": "পরিমাণ",
        "credit_limit_banner": "এআই ক্রেডিট লিমিট",
        "requested_bill": "চাওয়া বাকি/বিল",
        "approved_ratio": "লিমিট অনুপাত",
        "purchase_factor_label": "ক্রয়ের ধরন",
        "ai_engine_label": "সিদ্ধান্ত ইঞ্জিন",
        "waiting_credit_hint": "নিচে গ্রাহক, টাকার পরিমাণ ও পণ্যের বিবরণ দিন — AI Brain কেনাকাটা অনুযায়ী ক্রেডিট লিমিট ঠিক করবে।",
    },
    "hi": {
        "sign_in": "साइन इन",
        "new_user_signup": "नया उपयोगकर्ता पंजीकरण",
        "gmail_or_username": "जीमेल या यूज़रनेम",
        "gmail_address": "जीमेल पता",
        "username": "यूनिक यूज़रनेम",
        "password": "पासवर्ड",
        "new_password": "नया पासवर्ड (8+ अक्षर)",
        "confirm_password": "पासवर्ड की पुष्टि करें",
        "device_label": "डिवाइस का नाम (मल्टी-डिवाइस ट्रैकिंग)",
        "sign_in_btn": "साइन इन करें",
        "full_name": "पूरा नाम",
        "shop_name_kw": "दुकान का नाम और कीवर्ड",
        "language_label": "पसंदीदा भाषा",
        "create_account_btn": "खाता बनाएं और अनुमति दें",
        "smart_memory": "स्मार्ट मेमोरी:",
        "active": "चालू",
        "paused": "रुका हुआ",
        "sign_out": "साइन आउट",
        "terms_btn": "नियम और शर्तें",
        "tab_memory": "3. क्या याद है?",
        "tab_access": "4. एक्सेस, डिवाइस और शर्तें",
        "amount": "राशि (₹)",
        "run_check": "इतिहास जांचें",
        "save_credit_outcome": "उधार/भुगतान रिकॉर्ड सेव करें",
        "delivery_day": "डिलीवरी का दिन",
        "check_draft_po": "जांचें और ऑर्डर ड्राफ्ट करें",
        "record_delivery": "डिलीवरी परिणाम दर्ज करें (Geniffy में सेव)",
        "save_delivery_outcome": "डिलीवरी रिकॉर्ड सेव करें",
        "refresh": "रीफ्रेश",
        "forget_me": "मेमोरी मिटाएं (Forget Me)",
        "ask": "पूछें",
        "stored_memories": "सहेजी गई यादें (संपादन योग्य)",
        "multi_device_title": "एक साथ मल्टी-डिवाइस एक्सेस",
        "multi_device_desc": "एक ही Wi-Fi पर अपने फ़ोन, टैबलेट या दूसरे कंप्यूटर पर यह लिंक खोलें और उसी जीमेल/यूज़रनेम व पासवर्ड से लॉगिन करें।",
        "active_devices": "सक्रिय साइन-इन डिवाइस",
        "gmail_perm_title": "जीमेल अनुमति नियंत्रण",
        "delete_account_title": "मेरा खाता हटाएं",
        "delete_account_desc": "आपका खाता, सक्रिय सत्र और एक्सेल शीट से आपका विवरण स्थायी रूप से हटा देता है।",
        "delete_account_btn": "खाता हटाएं",
        "why_suggestion": "यह सुझाव क्यों",
        "smart_tip": "स्मार्ट काउंटर सलाह",
        "remembered_prefs": "याद रखी गई पसंद",
        "geniffy_notes": "Geniffy से प्राप्त नोट्स",
        "what_to_watch": "किस बात का ध्यान रखें",
        "next_step": "सुझाया गया अगला कदम",
        "qty": "मात्रा",
        "credit_limit_banner": "AI क्रेडिट लिमिट",
        "requested_bill": "मांगी गई उधार राशि",
        "approved_ratio": "लिमिट अनुपात",
        "purchase_factor_label": "खरीद का प्रकार",
        "ai_engine_label": "निर्णय इंजन",
        "waiting_credit_hint": "नीचे ग्राहक, राशि और सामान की जानकारी भरें — AI Brain खरीद के हिसाब से क्रेडिट लिमिट तय करेगा।",
    },
}


def localize_credit_eval(ev: dict[str, Any], lang: str, customer_name: str, amount_inr: float) -> dict[str, Any]:
    """Localize credit evaluation outcome messages for Bengali ('bn') and Hindi ('hi')."""
    if lang not in ("bn", "hi"):
        return ev
    if ev.get("ai_brain_used") and ev.get("ai_brain_lang") == lang:
        ev["limit_label"] = "প্রস্তাবিত নিরাপদ সীমা" if lang == "bn" else "सुझाई गई सुरक्षित सीमा"
        return ev
    badge = ev.get("badge")
    cap = ev.get("recommended_cap_inr", amount_inr)

    if lang == "bn":
        ev["limit_label"] = "প্রস্তাবিত নিরাপদ সীমা"
        if badge == "neutral":
            ev["decision"] = "মেমোরি বন্ধ · সাধারণ যাচাই"
            ev["reasons"] = [f"স্মার্ট মেমোরি বন্ধ থাকায় {customer_name}-এর আগের ইতিহাস দেখা হয়নি।"]
            ev["ai_tip"] = f"আগের পেমেন্ট ইতিহাস দেখতে স্মার্ট মেমোরি চালু করুন।"
        elif badge == "red":
            ev["decision"] = "নিরাপদ সীমা প্রযোজ্য"
            ev["reasons"] = [
                f"{customer_name}-এর আগের পেমেন্টে দেরি হওয়ার তথ্য পাওয়া গেছে।",
                f"₹{amount_inr:,.0f}-এর বদলে ₹{cap:,.0f} নিরাপদ সীমা রাখা ভালো।",
            ]
            ev["ai_tip"] = f"আজ {customer_name}-এর জন্য ₹{cap:,.0f}-এর মধ্যে সীমা রাখুন বা আংশিক অগ্রিম নিন।"
        elif badge == "green":
            ev["decision"] = "বিশ্বস্ত নিয়মিত গ্রাহক"
            ev["reasons"] = [f"{customer_name} নিয়মিত ও সময়মতো পেমেন্ট করেন।"]
            ev["ai_tip"] = f"{customer_name} বিশ্বস্ত গ্রাহক — নিশ্চিন্তে এগিয়ে যান।"
        else:
            ev["decision"] = "সতর্ক প্রাথমিক সীমা"
            ev["reasons"] = [f"{customer_name}-এর জন্য সংরক্ষিত নোট বা প্রাথমিক সীমা পর্যালোচনা করুন।"]
            ev["ai_tip"] = f"{customer_name}-এর নোট দেখে নিয়ে নিরাপদ সীমায় লেনদেন করুন।"
    elif lang == "hi":
        ev["limit_label"] = "सुझाई गई सुरक्षित सीमा"
        if badge == "neutral":
            ev["decision"] = "मेमोरी रुकी · सामान्य जांच"
            ev["reasons"] = [f"स्मार्ट मेमोरी बंद होने से {customer_name} का पिछला रिकॉर्ड नहीं देखा गया।"]
            ev["ai_tip"] = f"पिछला भुगतान इतिहास देखने के लिए स्मार्ट मेमोरी चालू करें।"
        elif badge == "red":
            ev["decision"] = "सुरक्षित सीमा सुझाई गई"
            ev["reasons"] = [
                f"पिछले नोट्स में {customer_name} के देर से भुगतान की जानकारी मिली है।",
                f"₹{amount_inr:,.0f} के बजाय ₹{cap:,.0f} की सुरक्षित सीमा रखना बेहतर है।",
            ]
            ev["ai_tip"] = f"आज {customer_name} के लिए ₹{cap:,.0f} की सीमा रखें या पहले आंशिक अग्रिम लें।"
        elif badge == "green":
            ev["decision"] = "भरोसेमंद नियमित ग्राहक"
            ev["reasons"] = [f"{customer_name} का भुगतान रिकॉर्ड समय पर और भरोसेमंद है।"]
            ev["ai_tip"] = f"{customer_name} भरोसेमंद ग्राहक हैं — आसानी से आगे बढ़ें।"
        else:
            ev["decision"] = "शुरुआती सुरक्षित सीमा"
            ev["reasons"] = [f"{customer_name} के पिछले नोट्स या शुरुआती सीमा की समीक्षा करें।"]
            ev["ai_tip"] = f"{customer_name} के रिकॉर्ड देखकर सुरक्षित राशि पर सहमति दें।"
    return ev


def localize_supplier_eval(ev: dict[str, Any], lang: str, supplier_name: str, delivery_day: str) -> dict[str, Any]:
    """Localize supplier PO evaluation messages for Bengali ('bn') and Hindi ('hi')."""
    if lang not in ("bn", "hi"):
        return ev
    badge = ev.get("badge")
    if lang == "bn":
        if badge == "neutral":
            ev["status"] = "মেমোরি বন্ধ · যাচাই ছাড়া অর্ডার"
            ev["alerts"] = [f"স্মার্ট মেমোরি বন্ধ — {supplier_name}-এর আগের ডেলিভারি নোট দেখা হয়নি।"]
            ev["action_items"] = [f"{supplier_name}-কে সাধারণ অর্ডার প্রস্তুত করা হচ্ছে ({delivery_day})।"]
            ev["ai_tip"] = f"{supplier_name}-এর আগের সমস্যা দেখতে স্মার্ট মেমোরি চালু করুন।"
        elif badge == "red":
            ev["status"] = "ডেলিভারির আগে যাচাই করুন"
            ev["alerts"] = [f"{supplier_name}-এর আগের ডেলিভারিতে গুণমান বা ওজন সংক্রান্ত সমস্যা পাওয়া গেছে।"]
            ev["action_items"] = ["রসিদে সই করার আগে মাল ওজন ও গুণমান যাচাই করে নিন।"]
            ev["ai_tip"] = f"{delivery_day}-এর অর্ডারে মালের ওজন ও মান অবশ্যই যাচাই করুন।"
        elif badge == "green":
            ev["status"] = "বিশ্বস্ত সরবরাহকারী · প্রস্তুত"
            ev["alerts"] = [f"{supplier_name}-এর বিরুদ্ধে কোনো নেতিবাচক অভিযোগ নেই।"]
            ev["action_items"] = [f"{delivery_day}-এর জন্য নির্ভয়ে অর্ডার পাঠান।"]
            ev["ai_tip"] = f"দোকানের ইতিহাস অনুযায়ী {supplier_name} নির্ভরযোগ্য।"
        else:
            ev["status"] = "নতুন সরবরাহকারী · মিলিয়ে নিন"
            ev["alerts"] = [f"{supplier_name}-এর জন্য আগে কোনো নোট সংরক্ষিত নেই।"]
            ev["action_items"] = ["অর্ডার পৌঁছানোর পর গুণমান ও পরিমাণ নোট করুন।"]
            ev["ai_tip"] = f"প্রথম ডেলিভারিতে {supplier_name}-এর চালান ভালোভাবে যাচাই করুন।"
    elif lang == "hi":
        if badge == "neutral":
            ev["status"] = "मेमोरी रुकी · बिना जांच ऑर्डर"
            ev["alerts"] = [f"स्मार्ट मेमोरी बंद है — {supplier_name} के पिछले डिलीवरी नोट्स नहीं देखे गए।"]
            ev["action_items"] = [f"{supplier_name} के लिए सामान्य ऑर्डर ड्राफ्ट किया जा रहा है ({delivery_day})।"]
            ev["ai_tip"] = f"{supplier_name} की पिछली डिलीवरी जांचने के लिए स्मार्ट मेमोरी चालू करें।"
        elif badge == "red":
            ev["status"] = "ऑर्डर से पहले जांच ज़रूरी"
            ev["alerts"] = [f"{supplier_name} की पिछली डिलीवरी में गुणवत्ता या वजन की समस्या दर्ज है।"]
            ev["action_items"] = ["चालान पर हस्ताक्षर करने से पहले वजन और गुणवत्ता की जांच करें।"]
            ev["ai_tip"] = f"{delivery_day} की डिलीवरी लेते समय माल की तुरंत जांच करें।"
        elif badge == "green":
            ev["status"] = "भरोसेमंद सप्लायर · तैयार"
            ev["alerts"] = [f"{supplier_name} के लिए कोई नकारात्मक शिकायत नहीं मिली है।"]
            ev["action_items"] = [f"{delivery_day} के लिए निश्चिंत होकर ऑर्डर भेजें।"]
            ev["ai_tip"] = f"आपकी दुकान के इतिहास के अनुसार {supplier_name} भरोसेमंद हैं।"
        else:
            ev["status"] = "नया सप्लायर · आने पर जांचें"
            ev["alerts"] = [f"{supplier_name} के लिए अभी कोई पिछला रिकॉर्ड नहीं है।"]
            ev["action_items"] = ["माल आने पर वजन और गुणवत्ता दर्ज करें।"]
            ev["ai_tip"] = f"पहली डिलीवरी में {supplier_name} के माल की स्पॉट-चेक जरूर करें।"
    return ev
