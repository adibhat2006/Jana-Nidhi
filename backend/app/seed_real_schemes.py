"""Idempotent seed script for Central & Karnataka government schemes.

Usage:
    python -m app.seed_real_schemes
"""

import csv
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import (
    Attribute,
    AttributeTranslation,
    Document,
    DocumentTranslation,
    EligibilityRule,
    Persona,
    PersonaAttribute,
    PersonaWeight,
    RuleTranslation,
    Scheme,
    SchemeDocument,
    SchemePersona,
    SchemeTranslation,
)

DEFAULT_SEED_DIR = Path(__file__).resolve().parent.parent / "seed"

# Short, low-risk Hindi translations for attribute questions/help and document names (needs_review=True).
_HI_ATTR_TRANSLATIONS: dict[str, tuple[str, str | None]] = {
    "age": ("आपकी आयु (वर्षों में) क्या है?", "वर्षों में अपनी पूर्ण आयु दर्ज करें।"),
    "gender": ("आपका लिंग क्या है?", "अपना लिंग चुनें।"),
    "state": ("आप किस राज्य में रहते हैं?", "अपना निवास राज्य चुनें।"),
    "district": ("आप किस जिले में रहते हैं?", "अपना जिला चुनें।"),
    "annual_income": (
        "आपके परिवार की वार्षिक आय (INR में) क्या है?",
        "परिवार की कुल वार्षिक आय।",
    ),
    "category": (
        "आपकी सामाजिक श्रेणी क्या है?",
        "आधिकारिक रिकॉर्ड के अनुसार श्रेणी चुनें।",
    ),
    "is_bpl": (
        "क्या आप गरीबी रेखा से नीचे (BPL) परिवार से हैं?",
        "मान्य BPL कार्ड होने पर हाँ चुनें।",
    ),
    "is_disabled": (
        "क्या आप दिव्यांग व्यक्ति हैं?",
        "दिव्यांग प्रमाणपत्र होने पर हाँ चुनें।",
    ),
    "is_minority": (
        "क्या आप अधिसूचित अल्पसंख्यक समुदाय से हैं?",
        "लागू होने पर हाँ चुनें।",
    ),
    "is_widow": ("क्या आप विधवा हैं?", "लागू होने पर हाँ चुनें।"),
    "education_level": (
        "आपका वर्तमान या उच्चतम शिक्षा स्तर क्या है?",
        "वर्तमान या पूर्ण शिक्षा स्तर चुनें।",
    ),
    "year_of_study": (
        "आप अपने वर्तमान पाठ्यक्रम के किस वर्ष में हैं?",
        "प्रथम वर्ष के लिए 1 आदि दर्ज करें।",
    ),
    "marks_percent": (
        "आपने पिछली परीक्षा में कितने प्रतिशत अंक प्राप्त किए?",
        "0 से 100 के बीच संख्या दर्ज करें।",
    ),
    "institution_type": (
        "आप किस प्रकार के शैक्षणिक संस्थान में पढ़ते हैं?",
        "सरकारी, सहायता प्राप्त या निजी चुनें।",
    ),
    "course_type": (
        "आप किस प्रकार के पाठ्यक्रम में नामांकित हैं?",
        "निकटतम पाठ्यक्रम श्रेणी चुनें।",
    ),
    "occupation_sector": (
        "आप किस व्यवसाय क्षेत्र में काम करते हैं?",
        "अपना मुख्य कार्य क्षेत्र चुनें।",
    ),
    "employment_status": (
        "आपकी वर्तमान रोज़गार स्थिति क्या है?",
        "अपनी वर्तमान स्थिति चुनें।",
    ),
    "monthly_wage": (
        "आपका मासिक वेतन या मजदूरी (INR में) क्या है?",
        "अपनी मासिक आय दर्ज करें।",
    ),
    "land_acres": (
        "आपके पास कितनी एकड़ कृषि भूमि है या आप खेती करते हैं?",
        "भूमि न होने पर 0 दर्ज करें।",
    ),
    "farmer_type": (
        "आपकी किसान श्रेणी क्या है?",
        "भूमि मालिक, बटाईदार या कृषि श्रमिक चुनें।",
    ),
    "is_entrepreneur": (
        "क्या आपका कोई छोटा व्यवसाय है या शुरू करने की योजना है?",
        "लागू होने पर हाँ चुनें।",
    ),
    "business_age_years": (
        "आपका व्यवसाय कितने वर्ष पुराना है?",
        "नए व्यवसाय के लिए 0 दर्ज करें।",
    ),
    "has_bank_account": (
        "क्या आपके पास सक्रिय बैंक खाता है?",
        "खाता होने पर हाँ चुनें।",
    ),
    "family_size": (
        "आपके परिवार में कितने सदस्य हैं?",
        "साथ रहने वाले सभी सदस्यों को शामिल करें।",
    ),
    "above_80_percentile_class12": (
        "क्या आप कक्षा 12 बोर्ड परीक्षा में 80वें पर्सेंटाइल से ऊपर हैं?",
        "हाँ या नहीं चुनें।",
    ),
    "regular_course": (
        "क्या आप नियमित (पूर्णकालिक) कॉलेज या विश्वविद्यालय पाठ्यक्रम में नामांकित हैं?",
        "हाँ या नहीं चुनें।",
    ),
    "is_construction_worker": (
        "क्या आप पंजीकृत भवन या निर्माण श्रमिक हैं?",
        "कल्याण बोर्ड में पंजीकृत होने पर हाँ चुनें।",
    ),
}

_HI_DOC_TRANSLATIONS: dict[str, str] = {
    "Identity Proof (e.g. Govt ID)": "पहचान प्रमाण (जैसे सरकारी आईडी)",
    "Income Certificate": "आय प्रमाणपत्र",
    "Caste / Category Certificate": "जाति / श्रेणी प्रमाणपत्र",
    "Bank Passbook": "बैंक पासबुक",
    "Latest Marks Card": "नवीनतम अंकतालिका",
    "Land Ownership / Tenancy Record": "भूमि स्वामित्व / काश्तकारी रिकॉर्ड",
    "Disability Certificate": "दिव्यांग प्रमाणपत्र",
    "BPL Ration Card": "बीपीएल राशन कार्ड",
    "Age Proof": "आयु प्रमाण",
    "Business Registration / Plan": "व्यवसाय पंजीकरण / योजना",
}

REAL_SCHEMES: list[dict] = [
    {
        "code": "KA_SSP_POSTMATRIC",
        "name_en": "Karnataka SSP Post-Matric Scholarship",
        "name_kn": "ಕರ್ನಾಟಕ SSP ಮೆಟ್ರಿಕ್ ನಂತರದ ವಿದ್ಯಾರ್ಥಿವೇತನ",
        "description_en": "State scholarship portal financial assistance for post-matric students in Karnataka.",
        "description_kn": "ಕರ್ನಾಟಕದ ಮೆಟ್ರಿಕ್ ನಂತರದ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ರಾಜ್ಯ ವಿದ್ಯಾರ್ಥಿವೇತನ ಪೋರ್ಟಲ್ ಆರ್ಥಿಕ ನೆರವು.",
        "level": "state",
        "state_code": "KA",
        "provider": "Government of Karnataka (SSP)",
        "benefit_type": "scholarship",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://ssp.postmatric.karnataka.gov.in/",
        "source_url": "https://ssp.postmatric.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["student"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Caste / Category Certificate",
            "Income Certificate",
            "Latest Marks Card",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "category",
                "in",
                ["SC", "ST", "OBC", "OTHER"],
                "Belongs to eligible reserved/minority category",
                "ಅರ್ಹ ಮೀಸಲು / ಅಲ್ಪಸಂಖ್ಯಾತ ವರ್ಗಕ್ಕೆ ಸೇರಿದ್ದೀರಿ",
            ),
            (
                1,
                "annual_income",
                "lte",
                250000,
                "Annual family income is up to ₹2,50,000",
                "ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ₹2,50,000 ಒಳಗಿದೆ",
            ),
            (
                1,
                "education_level",
                "in",
                ["pu", "diploma", "undergraduate", "postgraduate", "phd"],
                "Enrolled in post-matric education",
                "ಮೆಟ್ರಿಕ್ ನಂತರದ ಶಿಕ್ಷಣದಲ್ಲಿ ದಾಖಲಾಗಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "IN_NSP_CSS",
        "name_en": "NSP Central Sector Scheme of Scholarship",
        "name_kn": "NSP ಕೇಂದ್ರ ವಲಯದ ವಿದ್ಯಾರ್ಥಿವೇತನ ಯೋಜನೆ",
        "description_en": "Central Sector Scholarship for meritorious college and university students via National Scholarship Portal.",
        "description_kn": "ರಾಷ್ಟ್ರೀಯ ವಿದ್ಯಾರ್ಥಿವೇತನ ಪೋರ್ಟಲ್ ಮೂಲಕ ಪ್ರತಿಭಾವಂತ ಕಾಲೇಜು ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಕೇಂದ್ರ ವಿದ್ಯಾರ್ಥಿವೇತನ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of Education, Govt. of India",
        "benefit_type": "scholarship",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://scholarships.gov.in/",
        "source_url": "https://scholarships.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["student"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Income Certificate",
            "Latest Marks Card",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "education_level",
                "in",
                ["undergraduate", "postgraduate"],
                "Pursuing undergraduate or postgraduate degree",
                "ಪದವಿ ಅಥವಾ ಸ್ನಾತಕೋತ್ತರ ಪದವಿ ಓದುತ್ತಿದ್ದೀರಿ",
            ),
            (
                1,
                "above_80_percentile_class12",
                "eq",
                True,
                "Above 80th percentile in Class 12 board exam",
                "12ನೇ ತರಗತಿಯಲ್ಲಿ 80ನೇ ಶೇಕಡಾವಾರುಗಿಂತ ಹೆಚ್ಚು ಅಂಕ [verify]",
            ),
            (
                1,
                "regular_course",
                "eq",
                True,
                "Enrolled in a regular full-time course",
                "ನಿಯಮಿತ ಪೂರ್ಣಾವಧಿ ಕೋರ್ಸ್‌ನಲ್ಲಿ ಓದುತ್ತಿದ್ದೀರಿ [verify]",
            ),
            (
                1,
                "annual_income",
                "lte",
                450000,
                "Annual family income is up to ₹4,50,000",
                "ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ₹4,50,000 ಒಳಗಿದೆ",
            ),
        ],
    },
    {
        "code": "KA_VIDYASIRI",
        "name_en": "Karnataka Vidyasiri Food & Accommodation Assistance",
        "name_kn": "ಕರ್ನಾಟಕ ವಿದ್ಯಾಸಿರಿ ಊಟ ಮತ್ತು ವಸತಿ ಸಹಾಯ ಯೋಜನೆ",
        "description_en": "Monthly food and accommodation stipend for backward class and SC/ST post-matric students not residing in government hostels.",
        "description_kn": "ಸರ್ಕಾರಿ ಹಾಸ್ಟೆಲ್‌ನಲ್ಲಿಲ್ಲದ ಹಿಂದುಳಿದ ಮತ್ತು SC/ST ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಮಾಸಿಕ ಊಟ ಮತ್ತು ವಸತಿ ಭತ್ಯೆ.",
        "level": "state",
        "state_code": "KA",
        "provider": "Backward Classes Welfare Dept, Karnataka",
        "benefit_type": "scholarship",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://bcwd.karnataka.gov.in/",
        "source_url": "https://bcwd.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["student"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Caste / Category Certificate",
            "Income Certificate",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "category",
                "in",
                ["OBC", "SC", "ST"],
                "Belongs to OBC, SC, or ST category",
                "OBC, SC ಅಥವಾ ST ವರ್ಗಕ್ಕೆ ಸೇರಿದ್ದೀರಿ",
            ),
            (
                1,
                "annual_income",
                "lte",
                250000,
                "Annual family income is up to ₹2,50,000",
                "ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ₹2,50,000 ಒಳಗಿದೆ",
            ),
            (
                1,
                "education_level",
                "in",
                ["pu", "diploma", "undergraduate", "postgraduate"],
                "Enrolled in post-matric course",
                "ಮೆಟ್ರಿಕ್ ನಂತರದ ಕೋರ್ಸ್‌ನಲ್ಲಿ ಓದುತ್ತಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "IN_AICTE_PRAGATI",
        "name_en": "AICTE Pragati Scholarship for Girl Students",
        "name_kn": "AICTE ಪ್ರಗತಿ ವಿದ್ಯಾರ್ಥಿನಿಯರ ವಿದ್ಯಾರ್ಥಿವೇತನ",
        "description_en": "Technical education scholarship supporting girl students admitted to AICTE-approved degree or diploma programmes.",
        "description_kn": "AICTE ಮಾನ್ಯತೆ ಪಡೆದ ತಾಂತ್ರಿಕ ಪದವಿ ಅಥವಾ ಡಿಪ್ಲೊಮಾ ಓದುತ್ತಿರುವ ವಿದ್ಯಾರ್ಥಿನಿಯರಿಗೆ ವಿದ್ಯಾರ್ಥಿವೇತನ.",
        "level": "central",
        "state_code": None,
        "provider": "AICTE, Govt. of India",
        "benefit_type": "scholarship",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 3,
        "apply_url": "https://www.aicte-india.org/schemes/students-development-schemes/Pragati",
        "source_url": "https://www.aicte-india.org/",
        "is_active": True,
        "verification_note": None,
        "personas": ["student"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Income Certificate",
            "Latest Marks Card",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "gender",
                "eq",
                "female",
                "Applicant is a female student",
                "ಅರ್ಜಿದಾರರು ವಿದ್ಯಾರ್ಥಿನಿಯಾಗಿದ್ದಾರೆ",
            ),
            (
                1,
                "course_type",
                "in",
                ["engineering", "vocational"],
                "Enrolled in technical or vocational programme",
                "ತಾಂತ್ರಿಕ ಅಥವಾ ವೃತ್ತಿಪರ ಕೋರ್ಸ್‌ಗೆ ದಾಖಲಾಗಿದ್ದೀರಿ",
            ),
            (
                1,
                "annual_income",
                "lte",
                800000,
                "Annual family income is up to ₹8,00,000",
                "ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ₹8,00,000 ಒಳಗಿದೆ",
            ),
        ],
    },
    {
        "code": "IN_PM_KISAN",
        "name_en": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)",
        "description_en": "Direct income support of ₹6,000 per year in three equal instalments to landholding farmer families.",
        "description_kn": "ಭೂಹಿಡುವಳಿದಾರ ರೈತ ಕುಟುಂಬಗಳಿಗೆ ವಾರ್ಷಿಕ ₹6,000 ನೇರ ಆದಾಯ ಬೆಂಬಲ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of Agriculture & Farmers Welfare",
        "benefit_type": "cash",
        "benefit_kind": "cash",
        "annual_benefit_value": 6000.0,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://pmkisan.gov.in/",
        "source_url": "https://pmkisan.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["farmer_entrepreneur"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Land Ownership / Tenancy Record",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "farmer_type",
                "eq",
                "owner",
                "Landholding farmer family",
                "ಭೂಮಾಲೀಕ ರೈತ ಕುಟುಂಬ",
            ),
            (
                1,
                "land_acres",
                "gt",
                0,
                "Owns cultivable agricultural land",
                "ಕೃಷಿ ಯೋಗ್ಯ ಭೂಮಿಯನ್ನು ಹೊಂದಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "IN_PMFBY",
        "name_en": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (PMFBY)",
        "description_en": "Comprehensive crop insurance scheme protecting farmers against natural calamities, pests, and crop loss.",
        "description_kn": "ನೈಸರ್ಗಿಕ ವಿಕೋಪಗಳು ಮತ್ತು ಬೆಳೆ ನಷ್ಟದಿಂದ ರೈತರನ್ನು ರಕ್ಷಿಸುವ ಬೆಳೆ ವಿಮಾ ಯೋಜನೆ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of Agriculture & Farmers Welfare",
        "benefit_type": "insurance",
        "benefit_kind": "cover",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://pmfby.gov.in/",
        "source_url": "https://pmfby.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["farmer_entrepreneur"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Land Ownership / Tenancy Record",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "farmer_type",
                "in",
                ["owner", "tenant"],
                "Owner or tenant farmer cultivating notified crops",
                "ಭೂಮಾಲೀಕ ಅಥವಾ ಗೇಣಿ ರೈತರು",
            ),
            (
                1,
                "land_acres",
                "gt",
                0,
                "Cultivates agricultural land",
                "ಕೃಷಿ ಭೂಮಿಯಲ್ಲಿ ಸಾಗುವಳಿ ಮಾಡುತ್ತಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "IN_PMEGP",
        "name_en": "Prime Minister's Employment Generation Programme (PMEGP)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಉದ್ಯೋಗ ಸೃಜನ ಕಾರ್ಯಕ್ರಮ (PMEGP)",
        "description_en": "Credit-linked subsidy programme for setting up new micro-enterprises in manufacturing and service sectors.",
        "description_kn": "ಹೊಸ ಸಣ್ಣ ಉದ್ಯಮಗಳನ್ನು ಸ್ಥಾಪಿಸಲು ಸಾಲ-ಸಂಪರ್ಕಿತ ಸಬ್ಸಿಡಿ ಯೋಜನೆ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of MSME / KVIC",
        "benefit_type": "subsidy",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 4,
        "apply_url": "https://www.kviconline.gov.in/pmegp/",
        "source_url": "https://www.kviconline.gov.in/pmegp/",
        "is_active": True,
        "verification_note": None,
        "personas": ["farmer_entrepreneur"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Business Registration / Plan",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "age",
                "gte",
                18,
                "Applicant is at least 18 years old",
                "ಅರ್ಜಿದಾರರಿಗೆ ಕನಿಷ್ಠ 18 ವರ್ಷ ವಯಸ್ಸಾಗಿದೆ",
            ),
            (
                1,
                "is_entrepreneur",
                "eq",
                True,
                "Setting up a new micro-enterprise",
                "ಹೊಸ ಸಣ್ಣ ಉದ್ಯಮವನ್ನು ಪ್ರಾರಂಭಿಸುತ್ತಿದ್ದೀರಿ",
            ),
            (
                1,
                "business_age_years",
                "eq",
                0,
                "Applicable to new enterprise projects",
                "ಹೊಸ ಉದ್ಯಮ ಯೋಜನೆಗಳಿಗೆ ಅನ್ವಯಿಸುತ್ತದೆ",
            ),
        ],
    },
    {
        "code": "KA_GANGA_KALYANA",
        "name_en": "Karnataka Ganga Kalyana Irrigation Scheme",
        "name_kn": "ಕರ್ನಾಟಕ ಗಂಗಾ ಕಲ್ಯಾಣ ನೀರಾವರಿ ಯೋಜನೆ",
        "description_en": "Borewell and irrigation pump-set support for eligible farmers in Karnataka (corporation-specific guidelines pending).",
        "description_kn": "ಕರ್ನಾಟಕದ ಅರ್ಹ ರೈತರಿಗೆ ಬೋರ್‌ವೆಲ್ ಮತ್ತು ಪಂಪ್‌ಸೆಟ್ ಯೋಜನೆ (ಅಧಿಕೃತ ಮಾರ್ಗಸೂಚಿ ಬಾಕಿ ಇದೆ).",
        "level": "state",
        "state_code": "KA",
        "provider": "Government of Karnataka",
        "benefit_type": "subsidy",
        "benefit_kind": "in_kind",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 3,
        "apply_url": "https://kmdc.karnataka.gov.in/",
        "source_url": "https://kmdc.karnataka.gov.in/",
        "is_active": False,
        "verification_note": "Awaiting official guidelines",
        "personas": ["farmer_entrepreneur"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Land Ownership / Tenancy Record",
            "Caste / Category Certificate",
            "Income Certificate",
        ],
        "rules": [],
    },
    {
        "code": "IN_IGNOAPS",
        "name_en": "Indira Gandhi National Old Age Pension Scheme (IGNOAPS)",
        "name_kn": "ಇಂದಿರಾ ಗಾಂಧಿ ರಾಷ್ಟ್ರೀಯ ವೃದ್ಧಾಪ್ಯ ಪಿಂಚಣಿ ಯೋಜನೆ (IGNOAPS)",
        "description_en": "Monthly pension assistance for senior citizens aged 60 and above belonging to BPL households.",
        "description_kn": "ಬಿಪಿಎಲ್ ಕುಟುಂಬಗಳಿಗೆ ಸೇರಿದ 60 ವರ್ಷ ಮೇಲ್ಪಟ್ಟ ಹಿರಿಯ ನಾಗರಿಕರಿಗೆ ಮಾಸಿಕ ಪಿಂಚಣಿ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of Rural Development (NSAP)",
        "benefit_type": "pension",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://nsap.nic.in/",
        "source_url": "https://nsap.nic.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["senior_citizen"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Age Proof",
            "BPL Ration Card",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "age",
                "gte",
                60,
                "Age is 60 years or above",
                "ವಯಸ್ಸು 60 ವರ್ಷ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು",
            ),
            (
                1,
                "is_bpl",
                "eq",
                True,
                "Belongs to a BPL household",
                "ಬಿಪಿಎಲ್ ಕುಟುಂಬಕ್ಕೆ ಸೇರಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "KA_SANDHYA_SURAKSHA",
        "name_en": "Karnataka Sandhya Suraksha Yojana",
        "name_kn": "ಕರ್ನಾಟಕ ಸಂಧ್ಯಾ ಸುರಕ್ಷಾ ಯೋಜನೆ",
        "description_en": "Monthly social security pension for senior citizens aged 65+ in Karnataka with low annual income.",
        "description_kn": "ಕಡಿಮೆ ವಾರ್ಷಿಕ ಆದಾಯ ಹೊಂದಿರುವ ಕರ್ನಾಟಕದ 65+ ಹಿರಿಯ ನಾಗರಿಕರಿಗೆ ಮಾಸಿಕ ಪಿಂಚಣಿ.",
        "level": "state",
        "state_code": "KA",
        "provider": "Department of Social Security & Pensions, Karnataka",
        "benefit_type": "pension",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://sevasindhu.karnataka.gov.in/",
        "source_url": "https://sevasindhu.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["senior_citizen"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "Age Proof",
            "Income Certificate",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "age",
                "gte",
                65,
                "Age is 65 years or above",
                "ವಯಸ್ಸು 65 ವರ್ಷ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು",
            ),
            (
                1,
                "annual_income",
                "lte",
                20000,
                "Annual income is up to ₹20,000",
                "ವಾರ್ಷಿಕ ಆದಾಯ ₹20,000 ಒಳಗಿದೆ",
            ),
        ],
    },
    {
        "code": "IN_AB_VAY_VANDANA",
        "name_en": "Ayushman Bharat Vay Vandana (70+ Senior Cover)",
        "name_kn": "ಆಯುಷ್ಮಾನ್ ಭಾರತ್ ವಯ ವಂದನಾ (70+ ಹಿರಿಯರ ಆರೋಗ್ಯ ವಿಮೆ)",
        "description_en": "Free ₹5 lakh annual health insurance cover for all senior citizens aged 70 and above regardless of income.",
        "description_kn": "ಆದಾಯದ ಮಿತಿಯಿಲ್ಲದೆ 70 ವರ್ಷ ಮೇಲ್ಪಟ್ಟ ಎಲ್ಲಾ ಹಿರಿಯ ನಾಗರಿಕರಿಗೆ ₹5 ಲಕ್ಷ ವಾರ್ಷಿಕ ಆರೋಗ್ಯ ವಿಮೆ.",
        "level": "central",
        "state_code": None,
        "provider": "National Health Authority, Govt. of India",
        "benefit_type": "insurance",
        "benefit_kind": "cover",
        "annual_benefit_value": 500000.0,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://pmjay.gov.in/",
        "source_url": "https://pmjay.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["senior_citizen"],
        "documents": ["Identity Proof (e.g. Govt ID)", "Age Proof"],
        "rules": [
            (
                1,
                "age",
                "gte",
                70,
                "Senior citizen aged 70 years or above",
                "70 ವರ್ಷ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚಿನ ವಯಸ್ಸಿನ ಹಿರಿಯ ನಾಗರಿಕರು",
            ),
        ],
    },
    {
        "code": "IN_PM_SYM",
        "name_en": "e-Shram / Pradhan Mantri Shram Yogi Maandhan (PM-SYM)",
        "name_kn": "ಇ-ಶ್ರಮ್ / ಪ್ರಧಾನ ಮಂತ್ರಿ ಶ್ರಮ ಯೋಗಿ ಮಾನ್‌ಧನ್ (PM-SYM)",
        "description_en": "Voluntary and contributory pension scheme ensuring monthly pension after age 60 for unorganised sector workers.",
        "description_kn": "ಅಸಂಘಟಿತ ವಲಯದ ಕಾರ್ಮಿಕರಿಗೆ 60 ವರ್ಷದ ನಂತರ ಮಾಸಿಕ ಪಿಂಚಣಿ ಯೋಜನೆ.",
        "level": "central",
        "state_code": None,
        "provider": "Ministry of Labour & Employment",
        "benefit_type": "pension",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://maandhan.in/",
        "source_url": "https://eshram.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["employee"],
        "documents": ["Identity Proof (e.g. Govt ID)", "Bank Passbook"],
        "rules": [
            (
                1,
                "occupation_sector",
                "eq",
                "unorganised",
                "Works in the unorganised sector",
                "ಅಸಂಘಟಿತ ವಲಯದಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತಿದ್ದೀರಿ",
            ),
            (
                1,
                "age",
                "between",
                [18, 40],
                "Entry age between 18 and 40 years",
                "ವಯಸ್ಸು 18 ಮತ್ತು 40 ವರ್ಷಗಳ ನಡುವೆ ಇದೆ",
            ),
            (
                1,
                "monthly_wage",
                "lte",
                15000,
                "Monthly income is up to ₹15,000",
                "ಮಾಸಿಕ ಆದಾಯ ₹15,000 ಒಳಗಿದೆ",
            ),
        ],
    },
    {
        "code": "KA_KBOCWWB",
        "name_en": "Karnataka Building & Construction Workers Welfare Board",
        "name_kn": "ಕರ್ನಾಟಕ ಕಟ್ಟಡ ಮತ್ತು ಇತರೆ ನಿರ್ಮಾಣ ಕಾರ್ಮಿಕರ ಕಲ್ಯಾಣ ಮಂಡಳಿ",
        "description_en": "Welfare, medical, maternity, and education assistance for registered construction workers in Karnataka.",
        "description_kn": "ಕರ್ನಾಟಕದ ನೋಂದಾಯಿತ ನಿರ್ಮಾಣ ಕಾರ್ಮಿಕರಿಗೆ ಕಲ್ಯಾಣ, ವೈದ್ಯಕೀಯ ಮತ್ತು ಶೈಕ್ಷಣಿಕ ನೆರವು.",
        "level": "state",
        "state_code": "KA",
        "provider": "KBOCWWB, Dept. of Labour, Karnataka",
        "benefit_type": "cash",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 2,
        "apply_url": "https://karbwwb.karnataka.gov.in/",
        "source_url": "https://karbwwb.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["employee"],
        "documents": ["Identity Proof (e.g. Govt ID)", "Bank Passbook"],
        "rules": [
            (
                1,
                "is_construction_worker",
                "eq",
                True,
                "Registered building or construction worker",
                "ನೋಂದಾಯಿತ ಕಟ್ಟಡ ಅಥವಾ ನಿರ್ಮಾಣ ಕಾರ್ಮಿಕರು [verify]",
            ),
            (
                1,
                "age",
                "between",
                [18, 60],
                "Age between 18 and 60 years",
                "ವಯಸ್ಸು 18 ಮತ್ತು 60 ವರ್ಷಗಳ ನಡುವೆ ಇದೆ",
            ),
        ],
    },
    {
        "code": "IN_EPFO_PF",
        "name_en": "EPFO Employees' Provident Fund & Pension Awareness",
        "name_kn": "EPFO ನೌಕರರ ಭವಿಷ್ಯ ನಿಧಿ ಮತ್ತು ಪಿಂಚಣಿ ಮಾಹಿತಿ",
        "description_en": "Statutory retirement savings, EPS pension, and EDLI insurance coverage for organised sector employees.",
        "description_kn": "ಸಂಘಟಿತ ವಲಯದ ಉದ್ಯೋಗಿಗಳಿಗೆ ಭವಿಷ್ಯ ನಿಧಿ, ಪಿಂಚಣಿ ಮತ್ತು ವಿಮಾ ಸೌಲಭ್ಯಗಳು.",
        "level": "central",
        "state_code": None,
        "provider": "Employees' Provident Fund Organisation (EPFO)",
        "benefit_type": "pension",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://www.epfindia.gov.in/",
        "source_url": "https://www.epfindia.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["employee"],
        "documents": ["Identity Proof (e.g. Govt ID)", "Bank Passbook"],
        "rules": [
            (
                1,
                "occupation_sector",
                "eq",
                "organised",
                "Works in the organised sector",
                "ಸಂಘಟಿತ ವಲಯದಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತಿದ್ದೀರಿ",
            ),
            (
                1,
                "employment_status",
                "eq",
                "employed",
                "Currently employed",
                "ಪ್ರಸ್ತುತ ಉದ್ಯೋಗದಲ್ಲಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "KA_GRUHA_LAKSHMI",
        "name_en": "Karnataka Gruha Lakshmi Scheme",
        "name_kn": "ಕರ್ನಾಟಕ ಗೃಹ ಲಕ್ಷ್ಮಿ ಯೋಜನೆ",
        "description_en": "Monthly financial assistance to women heads of households in Karnataka.",
        "description_kn": "ಕರ್ನಾಟಕದ ಕುಟುಂಬದ ಯಜಮಾನಿಯರಿಗೆ ಮಾಸಿಕ ಆರ್ಥಿಕ ನೆರವು.",
        "level": "state",
        "state_code": "KA",
        "provider": "Dept. of Women & Child Development, Karnataka",
        "benefit_type": "cash",
        "benefit_kind": "cash",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://sevasindhugs.karnataka.gov.in/",
        "source_url": "https://sevasindhugs.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["general"],
        "documents": [
            "Identity Proof (e.g. Govt ID)",
            "BPL Ration Card",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "gender",
                "eq",
                "female",
                "Woman head of household",
                "ಕುಟುಂಬದ ಮಹಿಳಾ ಮುಖ್ಯಸ್ಥೆ",
            ),
            (
                1,
                "age",
                "gte",
                18,
                "Age is 18 years or above",
                "ವಯಸ್ಸು 18 ವರ್ಷ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು",
            ),
            (
                1,
                "annual_income",
                "lte",
                200000,
                "Non-taxpayer / eligible household income",
                "ಅರ್ಹ ಕುಟುಂಬದ ಆದಾಯ ಮಿತಿಯೊಳಗಿದೆ",
            ),
        ],
    },
    {
        "code": "KA_GRUHA_JYOTHI",
        "name_en": "Karnataka Gruha Jyothi Scheme",
        "name_kn": "ಕರ್ನಾಟಕ ಗೃಹ ಜ್ಯೋತಿ ಯೋಜನೆ",
        "description_en": "Free domestic electricity subsidy for residential households in Karnataka.",
        "description_kn": "ಕರ್ನಾಟಕದ ಗೃಹ ಬಳಕೆದಾರರಿಗೆ ಉಚಿತ ವಿದ್ಯುತ್ ಸಬ್ಸಿಡಿ.",
        "level": "state",
        "state_code": "KA",
        "provider": "Energy Department, Govt. of Karnataka",
        "benefit_type": "subsidy",
        "benefit_kind": "in_kind",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://sevasindhugs.karnataka.gov.in/",
        "source_url": "https://sevasindhugs.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["general"],
        "documents": ["Identity Proof (e.g. Govt ID)"],
        "rules": [
            (
                1,
                "age",
                "gte",
                18,
                "Adult residential electricity consumer",
                "ವಯಸ್ಕ ಗೃಹ ವಿದ್ಯುತ್ ಗ್ರಾಹಕರು",
            ),
        ],
    },
    {
        "code": "KA_ANNA_BHAGYA",
        "name_en": "Karnataka Anna Bhagya Scheme",
        "name_kn": "ಕರ್ನಾಟಕ ಅನ್ನ ಭಾಗ್ಯ ಯೋಜನೆ",
        "description_en": "Food security assistance for Antyodaya and BPL ration card households in Karnataka.",
        "description_kn": "ಕರ್ನಾಟಕದ ಬಿಪಿಎಲ್ ಮತ್ತು ಅಂತ್ಯೋದಯ ಪಡಿತರ ಚೀಟಿ ಕುಟುಂಬಗಳಿಗೆ ಆಹಾರ ಭದ್ರತಾ ನೆರವು.",
        "level": "state",
        "state_code": "KA",
        "provider": "Dept. of Food, Civil Supplies & Consumer Affairs, Karnataka",
        "benefit_type": "subsidy",
        "benefit_kind": "in_kind",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://ahara.karnataka.gov.in/",
        "source_url": "https://ahara.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["general"],
        "documents": [
            "BPL Ration Card",
            "Identity Proof (e.g. Govt ID)",
            "Bank Passbook",
        ],
        "rules": [
            (
                1,
                "is_bpl",
                "eq",
                True,
                "Holds BPL / Antyodaya ration card",
                "ಬಿಪಿಎಲ್ / ಅಂತ್ಯೋದಯ ಪಡಿತರ ಚೀಟಿ ಹೊಂದಿದ್ದೀರಿ",
            ),
        ],
    },
    {
        "code": "KA_AB_ARK",
        "name_en": "Ayushman Bharat – Arogya Karnataka (AB-ArK)",
        "name_kn": "ಆಯುಷ್ಮಾನ್ ಭಾರತ್ – ಆರೋಗ್ಯ ಕರ್ನಾಟಕ (AB-ArK)",
        "description_en": "Universal health assurance providing secondary and tertiary treatment for Karnataka residents.",
        "description_kn": "ಕರ್ನಾಟಕದ ನಿವಾಸಿಗಳಿಗೆ ದ್ವಿತೀಯ ಮತ್ತು ತೃತೀಯ ಹಂತದ ಆರೋಗ್ಯ ಚಿಕಿತ್ಸೆ.",
        "level": "state",
        "state_code": "KA",
        "provider": "Suvarna Arogya Suraksha Trust (SAST), Karnataka",
        "benefit_type": "insurance",
        "benefit_kind": "cover",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://sast.karnataka.gov.in/",
        "source_url": "https://sast.karnataka.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["general"],
        "documents": ["Identity Proof (e.g. Govt ID)", "BPL Ration Card"],
        "rules": [],
    },
    {
        "code": "IN_PMJDY",
        "name_en": "Pradhan Mantri Jan Dhan Yojana (PMJDY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಜನ್ ಧನ್ ಯೋಜನೆ (PMJDY)",
        "description_en": "Zero-balance basic savings bank account with RuPay debit card and accidental insurance cover.",
        "description_kn": "ರೂಪೇ ಡೆಬಿಟ್ ಕಾರ್ಡ್ ಮತ್ತು ಅಪಘಾತ ವಿಮಾ ಸೌಲಭ್ಯದೊಂದಿಗೆ ಶೂನ್ಯ-ಬ್ಯಾಲೆನ್ಸ್ ಬ್ಯಾಂಕ್ ಖಾತೆ.",
        "level": "central",
        "state_code": None,
        "provider": "Department of Financial Services, Ministry of Finance",
        "benefit_type": "insurance",
        "benefit_kind": "cover",
        "annual_benefit_value": None,
        "is_rolling": True,
        "difficulty": 1,
        "apply_url": "https://pmjdy.gov.in/",
        "source_url": "https://pmjdy.gov.in/",
        "is_active": True,
        "verification_note": None,
        "personas": ["general"],
        "documents": ["Identity Proof (e.g. Govt ID)"],
        "rules": [
            (
                1,
                "age",
                "gte",
                10,
                "Age is 10 years or above",
                "ವಯಸ್ಸು 10 ವರ್ಷ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು",
            ),
            (
                1,
                "has_bank_account",
                "eq",
                False,
                "Does not currently hold an active bank account",
                "ಪ್ರಸ್ತುತ ಸಕ್ರಿಯ ಬ್ಯಾಂಕ್ ಖಾತೆ ಹೊಂದಿಲ್ಲ",
            ),
        ],
    },
]


def _upsert_attr_translation(
    db: Session,
    attr_id: int,
    lang: str,
    question: str,
    help_text: str | None,
    needs_review: bool,
) -> None:
    t = db.get(AttributeTranslation, (attr_id, lang))
    if t is None:
        db.add(
            AttributeTranslation(
                attribute_id=attr_id,
                lang=lang,
                question=question,
                help=help_text,
                needs_review=needs_review,
            )
        )
    else:
        t.question = question
        t.help = help_text
        t.needs_review = needs_review


def _upsert_doc_translation(
    db: Session, doc_id: int, lang: str, name: str, needs_review: bool
) -> None:
    t = db.get(DocumentTranslation, (doc_id, lang))
    if t is None:
        db.add(
            DocumentTranslation(
                document_id=doc_id,
                lang=lang,
                name=name,
                needs_review=needs_review,
            )
        )
    else:
        t.name = name
        t.needs_review = needs_review


def _ensure_base_catalog(
    db: Session, seed_dir: Path
) -> tuple[dict[str, Persona], dict[str, Attribute], dict[str, Document]]:
    persona_by_code: dict[str, Persona] = {}
    with (seed_dir / "personas.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            code = row["code"].strip()
            p = db.scalar(select(Persona).where(Persona.code == code))
            if p is None:
                p = Persona(code=code, name_en=row["name_en"], name_kn=row["name_kn"])
                db.add(p)
                db.flush()
            persona_by_code[code] = p

    attr_by_code: dict[str, Attribute] = {}
    with (seed_dir / "attributes.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            code = row["code"].strip()
            a = db.scalar(select(Attribute).where(Attribute.code == code))
            enum_opts = (
                json.loads(row["enum_options"]) if row["enum_options"].strip() else None
            )
            if a is None:
                a = Attribute(
                    code=code,
                    data_type=row["data_type"].strip(),
                    enum_options=enum_opts,
                    question_en=row["question_en"],
                    question_kn=row["question_kn"],
                    help_en=row["help_en"] or None,
                    help_kn=row["help_kn"] or None,
                )
                db.add(a)
                db.flush()
            _upsert_attr_translation(db, a.id, "en", a.question_en, a.help_en, False)
            _upsert_attr_translation(
                db,
                a.id,
                "kn",
                a.question_kn,
                a.help_kn,
                "[verify]" in a.question_kn or "[verify]" in (a.help_kn or ""),
            )
            if code in _HI_ATTR_TRANSLATIONS:
                hi_q, hi_h = _HI_ATTR_TRANSLATIONS[code]
                _upsert_attr_translation(db, a.id, "hi", hi_q, hi_h, True)
            attr_by_code[code] = a

    with (seed_dir / "persona_attributes.csv").open(
        "r", encoding="utf-8", newline=""
    ) as f:
        for row in csv.DictReader(f):
            p = persona_by_code[row["persona_code"].strip()]
            a = attr_by_code[row["attribute_code"].strip()]
            if db.get(PersonaAttribute, (p.id, a.id)) is None:
                db.add(
                    PersonaAttribute(
                        persona_id=p.id,
                        attribute_id=a.id,
                        display_order=int(row["display_order"]),
                        is_core=row["is_core"].strip().lower() in {"true", "1"},
                    )
                )

    with (seed_dir / "weights.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            p = persona_by_code[row["persona_code"].strip()]
            if db.get(PersonaWeight, p.id) is None:
                db.add(
                    PersonaWeight(
                        persona_id=p.id,
                        w_benefit=float(row["w_benefit"]),
                        w_urgency=float(row["w_urgency"]),
                        w_ease=float(row["w_ease"]),
                    )
                )

    doc_by_name: dict[str, Document] = {}
    with (seed_dir / "documents.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name_en = row["name_en"].strip()
            d = db.scalar(select(Document).where(Document.name_en == name_en))
            if d is None:
                d = Document(name_en=name_en, name_kn=row["name_kn"].strip())
                db.add(d)
                db.flush()
            _upsert_doc_translation(db, d.id, "en", d.name_en, False)
            _upsert_doc_translation(db, d.id, "kn", d.name_kn, "[verify]" in d.name_kn)
            if name_en in _HI_DOC_TRANSLATIONS:
                _upsert_doc_translation(
                    db, d.id, "hi", _HI_DOC_TRANSLATIONS[name_en], True
                )
            doc_by_name[name_en] = d

    return persona_by_code, attr_by_code, doc_by_name


def seed_real_schemes(
    db: Session,
    *,
    remove_samples: bool = True,
    seed_dir: Path | None = None,
) -> int:
    """Load Central & Karnataka schemes as unverified and optionally remove sample schemes."""
    base = seed_dir or DEFAULT_SEED_DIR
    persona_by_code, attr_by_code, doc_by_name = _ensure_base_catalog(db, base)

    if remove_samples:
        for sample_scheme in db.scalars(
            select(Scheme).where(Scheme.is_sample.is_(True))
        ).all():
            db.delete(sample_scheme)
        db.flush()

    count = 0
    for item in REAL_SCHEMES:
        scheme = db.scalar(select(Scheme).where(Scheme.code == item["code"]))
        if scheme is None:
            scheme = Scheme(
                code=item["code"],
                name_en=item["name_en"],
                name_kn=item["name_kn"],
                description_en=item["description_en"],
                description_kn=item["description_kn"],
                level=item["level"],
                state_code=item["state_code"],
                provider=item["provider"],
                benefit_type=item["benefit_type"],
                benefit_kind=item["benefit_kind"],
                annual_benefit_value=item["annual_benefit_value"],
                deadline_date=None,
                is_rolling=item["is_rolling"],
                difficulty=item["difficulty"],
                apply_url=item["apply_url"],
                source_url=item["source_url"],
                last_verified_on=None,
                verification_status="unverified",
                verified_by=None,
                verified_on=None,
                verification_note=item["verification_note"],
                is_active=item["is_active"],
                is_sample=False,
            )
            db.add(scheme)
        else:
            scheme.name_en = item["name_en"]
            scheme.name_kn = item["name_kn"]
            scheme.description_en = item["description_en"]
            scheme.description_kn = item["description_kn"]
            scheme.level = item["level"]
            scheme.state_code = item["state_code"]
            scheme.provider = item["provider"]
            scheme.benefit_type = item["benefit_type"]
            scheme.benefit_kind = item["benefit_kind"]
            scheme.annual_benefit_value = item["annual_benefit_value"]
            scheme.is_rolling = item["is_rolling"]
            scheme.difficulty = item["difficulty"]
            scheme.apply_url = item["apply_url"]
            scheme.source_url = item["source_url"]
            scheme.last_verified_on = None
            scheme.verification_status = "unverified"
            scheme.verified_by = None
            scheme.verified_on = None
            scheme.verification_note = item["verification_note"]
            scheme.is_active = item["is_active"]
            scheme.is_sample = False
        db.flush()

        for lang, s_name, s_desc in [
            ("en", item["name_en"], item["description_en"]),
            ("kn", item["name_kn"], item["description_kn"]),
        ]:
            st = db.get(SchemeTranslation, (scheme.id, lang))
            needs_rev = lang == "kn" and ("[verify]" in s_name or "[verify]" in s_desc)
            if st is None:
                db.add(
                    SchemeTranslation(
                        scheme_id=scheme.id,
                        lang=lang,
                        name=s_name,
                        description=s_desc,
                        needs_review=needs_rev,
                    )
                )
            else:
                st.name = s_name
                st.description = s_desc
                st.needs_review = needs_rev

        for existing_sp in list(scheme.personas):
            db.delete(existing_sp)
        for existing_rule in list(scheme.rules):
            db.delete(existing_rule)
        for existing_doc in list(scheme.documents):
            db.delete(existing_doc)
        db.flush()

        for p_code in item["personas"]:
            db.add(
                SchemePersona(
                    scheme_id=scheme.id, persona_id=persona_by_code[p_code].id
                )
            )

        for group_no, attr_code, operator, value, reason_en, reason_kn in item["rules"]:
            rule = EligibilityRule(
                scheme_id=scheme.id,
                group_no=group_no,
                attribute_id=attr_by_code[attr_code].id,
                operator=operator,
                value_json=value,
                reason_en=reason_en,
                reason_kn=reason_kn,
            )
            db.add(rule)
            db.flush()
            for lang, reason in [("en", reason_en), ("kn", reason_kn)]:
                db.add(
                    RuleTranslation(
                        rule_id=rule.id,
                        lang=lang,
                        reason=reason,
                        needs_review=(lang == "kn" and "[verify]" in reason),
                    )
                )

        for doc_name in item["documents"]:
            if doc_name in doc_by_name:
                db.add(
                    SchemeDocument(
                        scheme_id=scheme.id,
                        document_id=doc_by_name[doc_name].id,
                        is_mandatory=True,
                    )
                )
        count += 1

    db.commit()
    return count


def main() -> None:
    """CLI entrypoint for `python -m app.seed_real_schemes`."""
    with SessionLocal() as db:
        loaded = seed_real_schemes(db)
        print(f"Loaded {loaded} schemes (unverified).")


if __name__ == "__main__":
    main()
