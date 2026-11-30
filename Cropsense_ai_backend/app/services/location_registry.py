"""Comprehensive Indian Location Registry, Normalization, and Alias Resolution Layer.

Provides robust, scalable location normalization for all 36 Indian states and union territories,
districts, district headquarters, aliases, spelling variations, transliterations, and PIN codes.
Preserves original historical dataset labels while enabling robust geocoding.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

# ==============================================================================
# 1. CORE STRING NORMALIZATION & ADMINISTRATIVE NOISE STRIPPING
# ==============================================================================

def normalize_label(value: Any) -> str:
    """Normalize location label by stripping diacritics, lowering case, and removing punctuation."""
    if value is None:
        return ""
    s = str(value).strip().casefold()
    if not s:
        return ""
    # If string contains latin letters, strip combining diacritics and non-word chars
    if re.search(r"[a-z]", s):
        decomposed = unicodedata.normalize("NFKD", s)
        without_diacritics = "".join(
            c for c in decomposed if not unicodedata.combining(c)
        )
        cleaned = re.sub(r"[^\w\s]", " ", without_diacritics)
    else:
        # Non-latin script (Indic: Devanagari, Kannada, Bengali, Tamil, Telugu):
        # Keep character marks/matras intact, only strip punctuation/whitespace
        cleaned = re.sub(r"[\s,.\-_/\\()\[\]{}|:;\"'`~!?@#$%^&*+=<>]+", " ", s)
    return " ".join(cleaned.split())

def strip_administrative_noise(text: str) -> str:
    """Strip common administrative suffix/prefix noise words."""
    normalized = normalize_label(text)
    words = normalized.split()
    filtered = [
        w for w in words
        if w not in {
            "district", "dist", "taluk", "taluka", "tehsil", "mandal",
            "division", "city", "hq", "headquarters", "dharwad", "nagar"
        }
    ]
    return " ".join(filtered) if filtered else normalized

# ==============================================================================
# 2. STATE CENTROIDS (ALL 36 STATES AND UNION TERRITORIES)
# ==============================================================================

STATE_CENTROIDS: dict[str, tuple[float, float, str]] = {
    "Andaman and Nicobar Islands": [
        11.6234,
        92.7265,
        "Port Blair"
    ],
    "Andhra Pradesh": [
        16.5062,
        80.648,
        "Amaravati"
    ],
    "Arunachal Pradesh": [
        27.0844,
        93.6053,
        "Itanagar"
    ],
    "Assam": [
        26.1445,
        91.7362,
        "Dispur"
    ],
    "Bihar": [
        25.6127,
        85.1589,
        "Patna"
    ],
    "Chandigarh": [
        30.7333,
        76.7794,
        "Chandigarh"
    ],
    "Chhattisgarh": [
        21.2514,
        81.6296,
        "Raipur"
    ],
    "Dadra and Nagar Haveli and Daman and Diu": [
        20.3974,
        72.8328,
        "Daman"
    ],
    "Delhi": [
        28.6139,
        77.209,
        "New Delhi"
    ],
    "Goa": [
        15.4909,
        73.8278,
        "Panaji"
    ],
    "Gujarat": [
        23.2156,
        72.6369,
        "Gandhinagar"
    ],
    "Haryana": [
        30.7333,
        76.7794,
        "Chandigarh"
    ],
    "Himachal Pradesh": [
        31.1048,
        77.1734,
        "Shimla"
    ],
    "Jammu and Kashmir": [
        34.0837,
        74.7973,
        "Srinagar"
    ],
    "Jharkhand": [
        23.3441,
        85.3096,
        "Ranchi"
    ],
    "Karnataka": [
        12.9716,
        77.5946,
        "Bengaluru"
    ],
    "Kerala": [
        8.5241,
        76.9366,
        "Thiruvananthapuram"
    ],
    "Ladakh": [
        34.1526,
        77.5771,
        "Leh"
    ],
    "Lakshadweep": [
        10.5667,
        72.6417,
        "Kavaratti"
    ],
    "Madhya Pradesh": [
        23.2599,
        77.4126,
        "Bhopal"
    ],
    "Maharashtra": [
        18.922,
        72.8347,
        "Mumbai"
    ],
    "Manipur": [
        24.817,
        93.9368,
        "Imphal"
    ],
    "Meghalaya": [
        25.5788,
        91.8933,
        "Shillong"
    ],
    "Mizoram": [
        23.7271,
        92.7176,
        "Aizawl"
    ],
    "Nagaland": [
        25.6751,
        94.1086,
        "Kohima"
    ],
    "Odisha": [
        20.2961,
        85.8245,
        "Bhubaneswar"
    ],
    "Puducherry": [
        11.9416,
        79.8083,
        "Puducherry"
    ],
    "Punjab": [
        30.7333,
        76.7794,
        "Chandigarh"
    ],
    "Rajasthan": [
        26.9124,
        75.7873,
        "Jaipur"
    ],
    "Sikkim": [
        27.3389,
        88.6065,
        "Gangtok"
    ],
    "Tamil Nadu": [
        13.0827,
        80.2707,
        "Chennai"
    ],
    "Telangana": [
        17.385,
        78.4867,
        "Hyderabad"
    ],
    "Tripura": [
        23.8315,
        91.2868,
        "Agartala"
    ],
    "Uttar Pradesh": [
        26.8467,
        80.9462,
        "Lucknow"
    ],
    "Uttarakhand": [
        30.3165,
        78.0322,
        "Dehradun"
    ],
    "West Bengal": [
        22.5726,
        88.3639,
        "Kolkata"
    ]
}

# ==============================================================================
# 3. STATE ALIASES & RECOGNITION
# ==============================================================================

STATE_ALIASES: dict[str, str] = {
    "andaman and nicobar islands": "Andaman and Nicobar Islands",
    "andaman and nicobar": "Andaman and Nicobar Islands",
    "andaman & nicobar": "Andaman and Nicobar Islands",
    "andaman & nicobar islands": "Andaman and Nicobar Islands",
    "andaman": "Andaman and Nicobar Islands",
    "nicobar": "Andaman and Nicobar Islands",
    "a & n islands": "Andaman and Nicobar Islands",
    "an": "Andaman and Nicobar Islands",
    "andhra pradesh": "Andhra Pradesh",
    "andhra": "Andhra Pradesh",
    "ap": "Andhra Pradesh",
    "\u0c06\u0c02\u0c27\u0c4d\u0c30\u0c2a\u0c4d\u0c30\u0c26\u0c47\u0c36\u0c4d": "Andhra Pradesh",
    "\u0906\u0902\u0927\u094d\u0930 \u092a\u094d\u0930\u0926\u0947\u0936": "Andhra Pradesh",
    "arunachal pradesh": "Arunachal Pradesh",
    "arunachal": "Arunachal Pradesh",
    "ar": "Arunachal Pradesh",
    "\u0905\u0930\u0941\u0923\u093e\u091a\u0932 \u092a\u094d\u0930\u0926\u0947\u0936": "Arunachal Pradesh",
    "assam": "Assam",
    "asom": "Assam",
    "as": "Assam",
    "\u0985\u09b8\u09ae": "Assam",
    "\u0905\u0938\u092e": "Assam",
    "bihar": "Bihar",
    "br": "Bihar",
    "\u092c\u093f\u0939\u093e\u0930": "Bihar",
    "chandigarh": "Chandigarh",
    "ch": "Chandigarh",
    "\u091a\u0902\u0921\u0940\u0917\u0922\u093c": "Chandigarh",
    "chhattisgarh": "Chhattisgarh",
    "chattisgarh": "Chhattisgarh",
    "cg": "Chhattisgarh",
    "ct": "Chhattisgarh",
    "\u091b\u0924\u094d\u0924\u0940\u0938\u0917\u0922\u093c": "Chhattisgarh",
    "dadra and nagar haveli and daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
    "dadra and nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
    "daman & diu": "Dadra and Nagar Haveli and Daman and Diu",
    "dnh": "Dadra and Nagar Haveli and Daman and Diu",
    "dd": "Dadra and Nagar Haveli and Daman and Diu",
    "delhi": "Delhi",
    "nct of delhi": "Delhi",
    "national capital territory of delhi": "Delhi",
    "new delhi": "Delhi",
    "dl": "Delhi",
    "\u0926\u093f\u0932\u094d\u0932\u0940": "Delhi",
    "\u0928\u0908 \u0926\u093f\u0932\u094d\u0932\u0940": "Delhi",
    "goa": "Goa",
    "ga": "Goa",
    "\u0917\u094b\u0935\u093e": "Goa",
    "gujarat": "Gujarat",
    "gj": "Gujarat",
    "\u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4": "Gujarat",
    "\u0917\u0941\u091c\u0930\u093e\u0924": "Gujarat",
    "haryana": "Haryana",
    "hr": "Haryana",
    "\u0939\u0930\u093f\u092f\u093e\u0923\u093e": "Haryana",
    "himachal pradesh": "Himachal Pradesh",
    "himachal": "Himachal Pradesh",
    "hp": "Himachal Pradesh",
    "\u0939\u093f\u092e\u093e\u091a\u0932 \u092a\u094d\u0930\u0926\u0947\u0936": "Himachal Pradesh",
    "jammu and kashmir": "Jammu and Kashmir",
    "jammu & kashmir": "Jammu and Kashmir",
    "jammu": "Jammu and Kashmir",
    "kashmir": "Jammu and Kashmir",
    "j&k": "Jammu and Kashmir",
    "jk": "Jammu and Kashmir",
    "\u091c\u092e\u094d\u092e\u0942 \u0914\u0930 \u0915\u0936\u094d\u092e\u0940\u0930": "Jammu and Kashmir",
    "jharkhand": "Jharkhand",
    "jh": "Jharkhand",
    "\u091d\u093e\u0930\u0916\u0902\u0921": "Jharkhand",
    "karnataka": "Karnataka",
    "ka": "Karnataka",
    "kn": "Karnataka",
    "mysore state": "Karnataka",
    "\u0c95\u0cb0\u0ccd\u0ca8\u0cbe\u0c9f\u0c95": "Karnataka",
    "\u0915\u0930\u094d\u0928\u093e\u091f\u0915": "Karnataka",
    "kerala": "Kerala",
    "kl": "Kerala",
    "\u0d15\u0d47\u0d30\u0d33\u0d02": "Kerala",
    "\u0915\u0947\u0930\u0932": "Kerala",
    "ladakh": "Ladakh",
    "la": "Ladakh",
    "\u0932\u0926\u094d\u0926\u093e\u0916": "Ladakh",
    "lakshadweep": "Lakshadweep",
    "ld": "Lakshadweep",
    "\u0932\u0915\u094d\u0937\u0926\u094d\u0935\u0940\u092a": "Lakshadweep",
    "madhya pradesh": "Madhya Pradesh",
    "mp": "Madhya Pradesh",
    "\u092e\u0927\u094d\u092f \u092a\u094d\u0930\u0926\u0947\u0936": "Madhya Pradesh",
    "maharashtra": "Maharashtra",
    "mh": "Maharashtra",
    "\u092e\u0939\u093e\u0930\u093e\u0937\u094d\u091f\u094d\u0930": "Maharashtra",
    "manipur": "Manipur",
    "mn": "Manipur",
    "\u092e\u0923\u093f\u092a\u0941\u0930": "Manipur",
    "meghalaya": "Meghalaya",
    "ml": "Meghalaya",
    "\u092e\u0947\u0918\u093e\u0932\u092f": "Meghalaya",
    "mizoram": "Mizoram",
    "mz": "Mizoram",
    "\u092e\u093f\u091c\u093c\u094b\u0930\u092e": "Mizoram",
    "nagaland": "Nagaland",
    "nl": "Nagaland",
    "\u0928\u093e\u0917\u093e\u0932\u0948\u0902\u0921": "Nagaland",
    "odisha": "Odisha",
    "orissa": "Odisha",
    "od": "Odisha",
    "or": "Odisha",
    "\u0b13\u0b21\u0b3c\u0b3f\u0b36\u0b3e": "Odisha",
    "\u0913\u0921\u093f\u0936\u093e": "Odisha",
    "\u0909\u0921\u093c\u0940\u0938\u093e": "Odisha",
    "puducherry": "Puducherry",
    "pondicherry": "Puducherry",
    "py": "Puducherry",
    "pondy": "Puducherry",
    "\u092a\u0941\u0921\u0941\u091a\u0947\u0930\u0940": "Puducherry",
    "\u092a\u093e\u0902\u0921\u093f\u091a\u0947\u0930\u0940": "Puducherry",
    "punjab": "Punjab",
    "pb": "Punjab",
    "\u0a2a\u0a70\u0a1c\u0a3e\u0a2c": "Punjab",
    "\u092a\u0902\u091c\u093e\u092c": "Punjab",
    "rajasthan": "Rajasthan",
    "rj": "Rajasthan",
    "\u0930\u093e\u091c\u0938\u094d\u0925\u093e\u0928": "Rajasthan",
    "sikkim": "Sikkim",
    "sk": "Sikkim",
    "\u0938\u093f\u0915\u094d\u0915\u093f\u092e": "Sikkim",
    "tamil nadu": "Tamil Nadu",
    "tamilnadu": "Tamil Nadu",
    "madras state": "Tamil Nadu",
    "tn": "Tamil Nadu",
    "\u0ba4\u0bae\u0bbf\u0bb4\u0bcd\u0ba8\u0bbe\u0b9f\u0bc1": "Tamil Nadu",
    "\u0924\u092e\u093f\u0932\u0928\u093e\u0921\u0941": "Tamil Nadu",
    "telangana": "Telangana",
    "tg": "Telangana",
    "ts": "Telangana",
    "\u0c24\u0c46\u0c32\u0c02\u0c17\u0c3e\u0c23": "Telangana",
    "\u0924\u0947\u0932\u0902\u0917\u093e\u0928\u093e": "Telangana",
    "tripura": "Tripura",
    "tr": "Tripura",
    "\u0924\u094d\u0930\u093f\u092a\u0941\u0930\u093e": "Tripura",
    "uttar pradesh": "Uttar Pradesh",
    "up": "Uttar Pradesh",
    "united provinces": "Uttar Pradesh",
    "\u0909\u0924\u094d\u0924\u0930 \u092a\u094d\u0930\u0926\u0947\u0936": "Uttar Pradesh",
    "uttarakhand": "Uttarakhand",
    "uttaranchal": "Uttarakhand",
    "uk": "Uttarakhand",
    "ua": "Uttarakhand",
    "\u0909\u0924\u094d\u0924\u0930\u093e\u0916\u0902\u0921": "Uttarakhand",
    "\u0909\u0924\u094d\u0924\u0930\u093e\u0902\u091a\u0932": "Uttarakhand",
    "west bengal": "West Bengal",
    "wb": "West Bengal",
    "bengal": "West Bengal",
    "paschim banga": "West Bengal",
    "\u09aa\u09b6\u09cd\u099a\u09bf\u09ae\u09ac\u0999\u09cd\u0997": "West Bengal",
    "\u092a\u0936\u094d\u091a\u093f\u092e \u092c\u0902\u0917\u093e\u0932": "West Bengal"
}

def get_canonical_state(state_name: str | None) -> str | None:
    """Resolve an input state name or alias to its canonical English state name."""
    if not state_name:
        return None
    cleaned = normalize_label(state_name)
    if cleaned in STATE_ALIASES:
        return STATE_ALIASES[cleaned]
    # Direct match against canonical names
    for canonical in STATE_CENTROIDS:
        if normalize_label(canonical) == cleaned:
            return canonical
    return None

# ==============================================================================
# 4. LOCATION ALIASES & SPELLING NORMALIZATION
# ==============================================================================

LOCATION_ALIASES: dict[str, list[str]] = {
    "bellary": [
        "ballari",
        "ballary",
        "bellari",
        "\u0cac\u0cb3\u0ccd\u0cb3\u0cbe\u0cb0\u0cbf",
        "\u092c\u0947\u0932\u094d\u0932\u093e\u0930\u0940",
        "\u092c\u0932\u094d\u0932\u093e\u0930\u0940"
    ],
    "ballari": [
        "bellary",
        "ballary",
        "bellari",
        "\u0cac\u0cb3\u0ccd\u0cb3\u0cbe\u0cb0\u0cbf",
        "\u092c\u0947\u0932\u094d\u0932\u093e\u0930\u0940",
        "\u092c\u0932\u094d\u0932\u093e\u0930\u0940"
    ],
    "bangalore": [
        "bengaluru",
        "bangaluru",
        "bengalore",
        "\u0cac\u0cc6\u0c82\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u092c\u0948\u0902\u0917\u0932\u094b\u0930",
        "\u092c\u0947\u0902\u0917\u0932\u0941\u0930\u0941",
        "\u092c\u0947\u0902\u0917\u0933\u0941\u0930\u0942"
    ],
    "bengaluru": [
        "bangalore",
        "bangaluru",
        "bengalore",
        "\u0cac\u0cc6\u0c82\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u092c\u0948\u0902\u0917\u0932\u094b\u0930",
        "\u092c\u0947\u0902\u0917\u0932\u0941\u0930\u0941",
        "\u092c\u0947\u0902\u0917\u0933\u0941\u0930\u0942"
    ],
    "mysore": [
        "mysuru",
        "maisuru",
        "\u0cae\u0cc8\u0cb8\u0cc2\u0cb0\u0cc1",
        "\u092e\u0948\u0938\u0942\u0930",
        "\u092e\u0948\u0938\u0941\u0930\u0941"
    ],
    "mysuru": [
        "mysore",
        "maisuru",
        "\u0cae\u0cc8\u0cb8\u0cc2\u0cb0\u0cc1",
        "\u092e\u0948\u0938\u0942\u0930",
        "\u092e\u0948\u0938\u0941\u0930\u0941"
    ],
    "gulbarga": [
        "kalaburagi",
        "kalburgi",
        "\u0c95\u0cb2\u0cac\u0cc1\u0cb0\u0c97\u0cbf",
        "\u0917\u0941\u0932\u092c\u0930\u094d\u0917\u093e",
        "\u0915\u0932\u092c\u0941\u0930\u094d\u0917\u0940",
        "\u0915\u0932\u092c\u0941\u0930\u0917\u0940"
    ],
    "kalaburagi": [
        "gulbarga",
        "kalburgi",
        "\u0c95\u0cb2\u0cac\u0cc1\u0cb0\u0c97\u0cbf",
        "\u0917\u0941\u0932\u092c\u0930\u094d\u0917\u093e",
        "\u0915\u0932\u092c\u0941\u0930\u094d\u0917\u0940",
        "\u0915\u0932\u092c\u0941\u0930\u0917\u0940"
    ],
    "belgaum": [
        "belagavi",
        "belgaon",
        "\u0cac\u0cc6\u0cb3\u0c97\u0cbe\u0cb5\u0cbf",
        "\u092c\u0947\u0932\u0917\u093e\u092e",
        "\u092c\u0947\u0932\u0917\u093e\u0935\u0940"
    ],
    "belagavi": [
        "belgaum",
        "belgaon",
        "\u0cac\u0cc6\u0cb3\u0c97\u0cbe\u0cb5\u0cbf",
        "\u092c\u0947\u0932\u0917\u093e\u092e",
        "\u092c\u0947\u0932\u0917\u093e\u0935\u0940"
    ],
    "gurgaon": [
        "gurugram",
        "gurugram haryana",
        "\u0917\u0941\u0921\u0917\u093e\u0901\u0935",
        "\u0917\u0941\u0930\u0941\u0917\u094d\u0930\u093e\u092e"
    ],
    "gurugram": [
        "gurgaon",
        "gurugram haryana",
        "\u0917\u0941\u0921\u0917\u093e\u0901\u0935",
        "\u0917\u0941\u0930\u0941\u0917\u094d\u0930\u093e\u092e"
    ],
    "allahabad": [
        "prayagraj",
        "illhaabad",
        "\u0907\u0932\u093e\u0939\u093e\u092c\u093e\u0926",
        "\u092a\u094d\u0930\u092f\u093e\u0917\u0930\u093e\u091c"
    ],
    "prayagraj": [
        "allahabad",
        "illhaabad",
        "\u0907\u0932\u093e\u0939\u093e\u092c\u093e\u0926",
        "\u092a\u094d\u0930\u092f\u093e\u0917\u0930\u093e\u091c"
    ],
    "bombay": [
        "mumbai",
        "bombaim",
        "\u092c\u0949\u092e\u094d\u092c\u0947",
        "\u092e\u0941\u0902\u092c\u0908"
    ],
    "mumbai": [
        "bombay",
        "bombaim",
        "\u092c\u0949\u092e\u094d\u092c\u0947",
        "\u092e\u0941\u0902\u092c\u0908"
    ],
    "calcutta": [
        "kolkata",
        "kolkatta",
        "\u0915\u0932\u0915\u0924\u094d\u0924\u093e",
        "\u0915\u094b\u0932\u0915\u093e\u0924\u093e"
    ],
    "kolkata": [
        "calcutta",
        "kolkatta",
        "\u0915\u0932\u0915\u0924\u094d\u0924\u093e",
        "\u0915\u094b\u0932\u0915\u093e\u0924\u093e"
    ],
    "madras": [
        "chennai",
        "chennapattanam",
        "\u092e\u0926\u094d\u0930\u093e\u0938",
        "\u091a\u0947\u0928\u094d\u0928\u0908"
    ],
    "chennai": [
        "madras",
        "chennapattanam",
        "\u092e\u0926\u094d\u0930\u093e\u0938",
        "\u091a\u0947\u0928\u094d\u0928\u0908"
    ],
    "hubli": [
        "hubballi",
        "hubli dharwad",
        "\u0cb9\u0cc1\u0cac\u0ccd\u0cac\u0cb3\u0ccd\u0cb3\u0cbf",
        "\u0939\u0941\u092c\u0932\u0940",
        "\u0939\u0941\u092c\u094d\u092c\u0932\u094d\u0932\u0940"
    ],
    "hubballi": [
        "hubli",
        "hubli dharwad",
        "\u0cb9\u0cc1\u0cac\u0ccd\u0cac\u0cb3\u0ccd\u0cb3\u0cbf",
        "\u0939\u0941\u092c\u0932\u0940",
        "\u0939\u0941\u092c\u094d\u092c\u0932\u094d\u0932\u0940"
    ],
    "bijapur": [
        "vijayapura",
        "vijayapur",
        "\u0cb5\u0cbf\u0c9c\u0caf\u0caa\u0cc1\u0cb0",
        "\u092c\u0940\u091c\u093e\u092a\u0941\u0930",
        "\u0935\u093f\u091c\u092f\u092a\u0941\u0930\u093e"
    ],
    "vijayapura": [
        "bijapur",
        "vijayapur",
        "\u0cb5\u0cbf\u0c9c\u0caf\u0caa\u0cc1\u0cb0",
        "\u092c\u0940\u091c\u093e\u092a\u0941\u0930",
        "\u0935\u093f\u091c\u092f\u092a\u0941\u0930\u093e"
    ],
    "mangalore": [
        "mangaluru",
        "\u0c95\u0cc1\u0ca1\u0ccd\u0cb2",
        "\u0cae\u0c82\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u092e\u0948\u0902\u0917\u0932\u094b\u0930",
        "\u092e\u0902\u0917\u0932\u0941\u0930\u0941"
    ],
    "mangaluru": [
        "mangalore",
        "\u0c95\u0cc1\u0ca1\u0ccd\u0cb2",
        "\u0cae\u0c82\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u092e\u0948\u0902\u0917\u0932\u094b\u0930",
        "\u092e\u0902\u0917\u0932\u0941\u0930\u0941"
    ],
    "shimoga": [
        "shivamogga",
        "\u0cb6\u0cbf\u0cb5\u0cae\u0cca\u0c97\u0ccd\u0c97",
        "\u0936\u093f\u092e\u094b\u0917\u093e",
        "\u0936\u093f\u0935\u092e\u094b\u0917\u094d\u0917\u093e"
    ],
    "shivamogga": [
        "shimoga",
        "\u0cb6\u0cbf\u0cb5\u0cae\u0cca\u0c97\u0ccd\u0c97",
        "\u0936\u093f\u092e\u094b\u0917\u093e",
        "\u0936\u093f\u0935\u092e\u094b\u0917\u094d\u0917\u093e"
    ],
    "chikmagalur": [
        "chikkamagaluru",
        "\u0c9a\u0cbf\u0c95\u0ccd\u0c95\u0cae\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u091a\u093f\u0915\u092e\u0917\u0932\u0942\u0930",
        "\u091a\u093f\u0915\u094d\u0915\u092e\u0917\u0932\u0941\u0930\u0941"
    ],
    "chikkamagaluru": [
        "chikmagalur",
        "\u0c9a\u0cbf\u0c95\u0ccd\u0c95\u0cae\u0c97\u0cb3\u0cc2\u0cb0\u0cc1",
        "\u091a\u093f\u0915\u092e\u0917\u0932\u0942\u0930",
        "\u091a\u093f\u0915\u094d\u0915\u092e\u0917\u0932\u0941\u0930\u0941"
    ],
    "coorg": [
        "kodagu",
        "\u0c95\u0cca\u0ca1\u0c97\u0cc1",
        "\u0915\u0942\u0930\u094d\u0917",
        "\u0915\u094b\u0921\u093e\u0917\u0941"
    ],
    "kodagu": [
        "coorg",
        "\u0c95\u0cca\u0ca1\u0c97\u0cc1",
        "\u0915\u0942\u0930\u094d\u0917",
        "\u0915\u094b\u0921\u093e\u0917\u0941"
    ],
    "poona": [
        "pune",
        "\u092a\u0941\u0923\u0947"
    ],
    "pune": [
        "poona",
        "\u092a\u0941\u0923\u0947"
    ],
    "baroda": [
        "vadodara",
        "\u0ab5\u0aa1\u0acb\u0aa6\u0ab0\u0abe",
        "\u0935\u0921\u094b\u0926\u0930\u093e",
        "\u092c\u0921\u093c\u094c\u0926\u093e"
    ],
    "vadodara": [
        "baroda",
        "\u0ab5\u0aa1\u0acb\u0aa6\u0ab0\u0abe",
        "\u0935\u0921\u094b\u0926\u0930\u093e",
        "\u092c\u0921\u093c\u094c\u0926\u093e"
    ],
    "ahmedabad": [
        "amdavad",
        "\u0905\u0939\u092e\u0926\u093e\u092c\u093e\u0926",
        "\u0a85\u0aae\u0aa6\u0abe\u0ab5\u0abe\u0aa6"
    ],
    "amdavad": [
        "ahmedabad",
        "\u0905\u0939\u092e\u0926\u093e\u092c\u093e\u0926",
        "\u0a85\u0aae\u0aa6\u0abe\u0ab5\u0abe\u0aa6"
    ],
    "cochin": [
        "kochi",
        "\u0915\u094b\u091a\u094d\u091a\u093f",
        "\u0915\u094b\u091a\u0940\u0928"
    ],
    "kochi": [
        "cochin",
        "\u0915\u094b\u091a\u094d\u091a\u093f",
        "\u0915\u094b\u091a\u0940\u0928"
    ],
    "trivandrum": [
        "thiruvananthapuram",
        "\u0924\u094d\u0930\u093f\u0935\u0947\u0902\u0926\u094d\u0930\u092e",
        "\u0924\u093f\u0930\u0941\u0935\u0928\u0902\u0924\u092a\u0941\u0930\u092e"
    ],
    "thiruvananthapuram": [
        "trivandrum",
        "\u0924\u094d\u0930\u093f\u0935\u0947\u0902\u0926\u094d\u0930\u092e",
        "\u0924\u093f\u0930\u0941\u0935\u0928\u0902\u0924\u092a\u0941\u0930\u092e"
    ],
    "calicut": [
        "kozhikode",
        "\u0915\u093e\u0932\u0940\u0915\u091f",
        "\u0915\u094b\u091d\u093f\u0915\u094b\u0921"
    ],
    "kozhikode": [
        "calicut",
        "\u0915\u093e\u0932\u0940\u0915\u091f",
        "\u0915\u094b\u091d\u093f\u0915\u094b\u0921"
    ],
    "simla": [
        "shimla",
        "\u0936\u093f\u092e\u0932\u093e"
    ],
    "shimla": [
        "simla",
        "\u0936\u093f\u092e\u0932\u093e"
    ],
    "banaras": [
        "varanasi",
        "kashi",
        "\u0935\u093e\u0930\u093e\u0923\u0938\u0940",
        "\u092c\u0928\u093e\u0930\u0938",
        "\u0915\u093e\u0936\u0940"
    ],
    "varanasi": [
        "banaras",
        "kashi",
        "\u0935\u093e\u0930\u093e\u0923\u0938\u0940",
        "\u092c\u0928\u093e\u0930\u0938",
        "\u0915\u093e\u0936\u0940"
    ],
    "kashi": [
        "varanasi",
        "banaras",
        "\u0935\u093e\u0930\u093e\u0923\u0938\u0940",
        "\u092c\u0928\u093e\u0930\u0938",
        "\u0915\u093e\u0936\u0940"
    ],
    "faizabad": [
        "ayodhya",
        "\u092b\u0948\u091c\u093e\u092c\u093e\u0926",
        "\u0905\u092f\u094b\u0927\u094d\u092f\u093e"
    ],
    "ayodhya": [
        "faizabad",
        "\u092b\u0948\u091c\u093e\u092c\u093e\u0926",
        "\u0905\u092f\u094b\u0927\u094d\u092f\u093e"
    ],
    "orissa": [
        "odisha",
        "\u0913\u0921\u093f\u0936\u093e",
        "\u0909\u0921\u093c\u0940\u0938\u093e"
    ],
    "odisha": [
        "orissa",
        "\u0913\u0921\u093f\u0936\u093e",
        "\u0909\u0921\u093c\u0940\u0938\u093e"
    ],
    "pondicherry": [
        "puducherry",
        "\u092a\u093e\u0902\u0921\u093f\u091a\u0947\u0930\u0940",
        "\u092a\u0941\u0921\u0941\u091a\u0947\u0930\u0940"
    ],
    "puducherry": [
        "pondicherry",
        "\u092a\u093e\u0902\u0921\u093f\u091a\u0947\u0930\u0940",
        "\u092a\u0941\u0921\u0941\u091a\u0947\u0930\u0940"
    ],
    "waltair": [
        "visakhapatnam",
        "vizag",
        "\u0935\u093f\u0936\u093e\u0916\u093e\u092a\u091f\u094d\u091f\u0928\u092e",
        "\u0935\u093e\u0932\u094d\u091f\u0947\u092f\u0930"
    ],
    "vizag": [
        "visakhapatnam",
        "waltair",
        "\u0935\u093f\u0936\u093e\u0916\u093e\u092a\u091f\u094d\u091f\u0928\u092e",
        "\u0935\u093e\u0932\u094d\u091f\u0947\u092f\u0930"
    ],
    "visakhapatnam": [
        "vizag",
        "waltair",
        "\u0935\u093f\u0936\u093e\u0916\u093e\u092a\u091f\u094d\u091f\u0928\u092e"
    ],
    "cawnpore": [
        "kanpur",
        "\u0915\u093e\u0928\u092a\u0941\u0930"
    ],
    "kanpur": [
        "cawnpore",
        "\u0915\u093e\u0928\u092a\u0941\u0930"
    ],
    "gauhati": [
        "guwahati",
        "\u0917\u0941\u0935\u093e\u0939\u093e\u091f\u0940"
    ],
    "guwahati": [
        "gauhati",
        "\u0917\u0941\u0935\u093e\u0939\u093e\u091f\u0940"
    ]
}

def are_location_aliases(name1: str, name2: str) -> bool:
    """Check if two location names are equivalent aliases, translations, or identical."""
    n1 = normalize_label(name1)
    n2 = normalize_label(name2)
    if not n1 or not n2:
        return False
    if n1 == n2:
        return True
    
    s1 = strip_administrative_noise(name1)
    s2 = strip_administrative_noise(name2)
    if s1 and s2 and s1 == s2:
        return True
    
    # Check alias dictionary
    aliases_1 = LOCATION_ALIASES.get(n1, []) + LOCATION_ALIASES.get(s1, [])
    if n2 in aliases_1 or s2 in aliases_1:
        return True
    
    aliases_2 = LOCATION_ALIASES.get(n2, []) + LOCATION_ALIASES.get(s2, [])
    if n1 in aliases_2 or s1 in aliases_2:
        return True
        
    return False

def get_aliases_for_name(name: str) -> list[str]:
    """Retrieve known alternate names or spelling variants for a given place name."""
    norm = normalize_label(name)
    stripped = strip_administrative_noise(name)
    results = set()
    for variant in [norm, stripped]:
        if variant in LOCATION_ALIASES:
            results.update(LOCATION_ALIASES[variant])
    return sorted(results)

# ==============================================================================
# 5. CROSS-STATE AMBIGUITIES & DISAMBIGUATION
# ==============================================================================

CROSS_STATE_AMBIGUITIES: dict[str, list[str]] = {
    "salem": [
        "Tamil Nadu",
        "West Bengal"
    ],
    "aurangabad": [
        "Maharashtra",
        "Bihar"
    ],
    "bilaspur": [
        "Chhattisgarh",
        "Himachal Pradesh"
    ],
    "bijapur": [
        "Karnataka",
        "Chhattisgarh"
    ],
    "balrampur": [
        "Uttar Pradesh",
        "Chhattisgarh"
    ],
    "pratapgarh": [
        "Uttar Pradesh",
        "Rajasthan"
    ],
    "hamirpur": [
        "Himachal Pradesh",
        "Uttar Pradesh"
    ],
    "rampur": [
        "Uttar Pradesh",
        "Himachal Pradesh"
    ],
    "dhar": [
        "Madhya Pradesh",
        "Rajasthan"
    ],
    "chhatarpur": [
        "Madhya Pradesh",
        "Jharkhand"
    ]
}

def is_ambiguous_across_states(name: str) -> bool:
    """Return True if a place name exists in multiple states and requires state qualification."""
    cleaned = strip_administrative_noise(name)
    return cleaned in CROSS_STATE_AMBIGUITIES

def get_ambiguous_states(name: str) -> list[str]:
    """Return the list of states where this ambiguous place name exists."""
    cleaned = strip_administrative_noise(name)
    return CROSS_STATE_AMBIGUITIES.get(cleaned, [])

# ==============================================================================
# 6. DISTRICT REFERENCE DATA (COORDINATES FOR ALL 36 STATES/UTS)
# ==============================================================================

DISTRICT_COORDS: dict[str, dict[str, tuple[str, float, float]]] = {
    "Andaman and Nicobar Islands": {
        "NICOBARS": [
            "Nicobars",
            9.1549,
            92.7564
        ],
        "NORTH AND MIDDLE ANDAMAN": [
            "North and Middle Andaman",
            12.52,
            92.93
        ],
        "SOUTH ANDAMANS": [
            "South Andaman",
            11.6234,
            92.7265
        ]
    },
    "Andhra Pradesh": {
        "ANANTAPUR": [
            "Ananthapuramu",
            14.6819,
            77.6006
        ],
        "CHITTOOR": [
            "Chittoor",
            13.2172,
            79.1003
        ],
        "EAST GODAVARI": [
            "Kakinada",
            16.9891,
            82.2475
        ],
        "GUNTUR": [
            "Guntur",
            16.3067,
            80.4365
        ],
        "KADAPA": [
            "Kadapa",
            14.4673,
            78.8242
        ],
        "KRISHNA": [
            "Machilipatnam",
            16.1875,
            81.1389
        ],
        "KURNOOL": [
            "Kurnool",
            15.8281,
            78.0373
        ],
        "PRAKASAM": [
            "Ongole",
            15.5057,
            80.0499
        ],
        "SPSR NELLORE": [
            "Nellore",
            14.4426,
            79.9865
        ],
        "SRIKAKULAM": [
            "Srikakulam",
            18.2969,
            83.8968
        ],
        "VISAKHAPATANAM": [
            "Visakhapatnam",
            17.6868,
            83.2185
        ],
        "VIZIANAGARAM": [
            "Vizianagaram",
            18.1067,
            83.3956
        ],
        "WEST GODAVARI": [
            "Eluru",
            16.7107,
            81.0952
        ]
    },
    "Arunachal Pradesh": {
        "ANJAW": [
            "Hawai",
            27.892,
            96.536
        ],
        "CHANGLANG": [
            "Changlang",
            27.1265,
            95.736
        ],
        "DIBANG VALLEY": [
            "Anini",
            28.7907,
            95.9038
        ],
        "EAST KAMENG": [
            "Seppa",
            27.3556,
            93.0372
        ],
        "EAST SIANG": [
            "Pasighat",
            28.0664,
            95.3267
        ],
        "KURUNG KUMEY": [
            "Koloriang",
            27.9,
            93.35
        ],
        "LOHIT": [
            "Tezu",
            27.9167,
            96.1667
        ],
        "LONGDING": [
            "Longding",
            26.85,
            95.25
        ],
        "LOWER DIBANG VALLEY": [
            "Roing",
            28.1389,
            95.8394
        ],
        "LOWER SUBANSIRI": [
            "Ziro",
            27.595,
            93.834
        ],
        "NAMSAI": [
            "Namsai",
            27.67,
            95.86
        ],
        "PAPUM PARE": [
            "Yupia",
            27.14,
            93.7
        ],
        "TAWANG": [
            "Tawang",
            27.5861,
            91.8594
        ],
        "TIRAP": [
            "Khonsa",
            27.0167,
            95.5667
        ],
        "UPPER SIANG": [
            "Yingkiong",
            28.62,
            94.99
        ],
        "UPPER SUBANSIRI": [
            "Daporijo",
            27.98,
            94.22
        ],
        "WEST KAMENG": [
            "Bomdila",
            27.2645,
            92.4159
        ],
        "WEST SIANG": [
            "Aalo",
            28.17,
            94.8
        ]
    },
    "Assam": {
        "BAKSA": [
            "Mushalpur",
            26.58,
            91.4
        ],
        "BARPETA": [
            "Barpeta",
            26.32,
            91.01
        ],
        "BONGAIGAON": [
            "Bongaigaon",
            26.48,
            90.56
        ],
        "CACHAR": [
            "Silchar",
            24.8333,
            92.7789
        ],
        "CHIRANG": [
            "Kajalgaon",
            26.53,
            90.52
        ],
        "DARRANG": [
            "Mangaldai",
            26.4361,
            92.0322
        ],
        "DHEMAJI": [
            "Dhemaji",
            27.48,
            94.58
        ],
        "DHUBRI": [
            "Dhubri",
            26.02,
            89.98
        ],
        "DIBRUGARH": [
            "Dibrugarh",
            27.4728,
            94.912
        ],
        "DIMA HASAO": [
            "Haflong",
            25.18,
            93.02
        ],
        "GOALPARA": [
            "Goalpara",
            26.17,
            90.62
        ],
        "GOLAGHAT": [
            "Golaghat",
            26.52,
            93.97
        ],
        "HAILAKANDI": [
            "Hailakandi",
            24.68,
            92.56
        ],
        "JORHAT": [
            "Jorhat",
            26.7509,
            94.2037
        ],
        "KAMRUP": [
            "Amingaon",
            26.18,
            91.68
        ],
        "KAMRUP METRO": [
            "Guwahati",
            26.1445,
            91.7362
        ],
        "KARBI ANGLONG": [
            "Diphu",
            25.84,
            93.43
        ],
        "KARIMGANJ": [
            "Karimganj",
            24.87,
            92.35
        ],
        "KOKRAJHAR": [
            "Kokrajhar",
            26.4,
            90.27
        ],
        "LAKHIMPUR": [
            "North Lakhimpur",
            27.23,
            94.1
        ],
        "MARIGAON": [
            "Morigaon",
            26.25,
            92.34
        ],
        "NAGAON": [
            "Nagaon",
            26.35,
            92.68
        ],
        "NALBARI": [
            "Nalbari",
            26.44,
            91.44
        ],
        "SIVASAGAR": [
            "Sivasagar",
            26.9826,
            94.6425
        ],
        "SONITPUR": [
            "Tezpur",
            26.6338,
            92.8006
        ],
        "TINSUKIA": [
            "Tinsukia",
            27.5,
            95.3667
        ],
        "UDALGURI": [
            "Udalguri",
            26.745,
            92.096
        ]
    },
    "Bihar": {
        "ARARIA": [
            "Araria",
            26.15,
            87.52
        ],
        "ARWAL": [
            "Arwal",
            25.24,
            84.67
        ],
        "BANKA": [
            "Banka",
            24.88,
            86.92
        ],
        "BEGUSARAI": [
            "Begusarai",
            25.4185,
            86.1339
        ],
        "BHAGALPUR": [
            "Bhagalpur",
            25.2425,
            86.9842
        ],
        "BHOJPUR": [
            "Arrah",
            25.56,
            84.67
        ],
        "BUXAR": [
            "Buxar",
            25.57,
            83.98
        ],
        "DARBHANGA": [
            "Darbhanga",
            26.1542,
            85.8918
        ],
        "GAYA": [
            "Gaya",
            24.7914,
            85.0002
        ],
        "GOPALGANJ": [
            "Gopalganj",
            26.47,
            84.44
        ],
        "JAMUI": [
            "Jamui",
            24.92,
            86.22
        ],
        "JEHANABAD": [
            "Jehanabad",
            25.21,
            84.99
        ],
        "KAIMUR (BHABUA)": [
            "Bhabua",
            25.05,
            83.61
        ],
        "KATIHAR": [
            "Katihar",
            25.53,
            87.58
        ],
        "KHAGARIA": [
            "Khagaria",
            25.5,
            86.48
        ],
        "KISHANGANJ": [
            "Kishanganj",
            26.1,
            87.95
        ],
        "LAKHISARAI": [
            "Lakhisarai",
            25.17,
            86.09
        ],
        "MADHEPURA": [
            "Madhepura",
            25.92,
            86.79
        ],
        "MADHUBANI": [
            "Madhubani",
            26.35,
            86.07
        ],
        "MUNGER": [
            "Munger",
            25.3757,
            86.4744
        ],
        "MUZAFFARPUR": [
            "Muzaffarpur",
            26.1209,
            85.3647
        ],
        "NALANDA": [
            "Bihar Sharif",
            25.197,
            85.518
        ],
        "NAWADA": [
            "Nawada",
            24.88,
            85.54
        ],
        "PASHCHIM CHAMPARAN": [
            "Bettiah",
            26.8,
            84.5
        ],
        "PATNA": [
            "Patna",
            25.6127,
            85.1589
        ],
        "PURBI CHAMPARAN": [
            "Motihari",
            26.65,
            84.92
        ],
        "PURNIA": [
            "Purnia",
            25.7771,
            87.4753
        ],
        "ROHTAS": [
            "Sasaram",
            24.95,
            84.03
        ],
        "SAHARSA": [
            "Saharsa",
            25.88,
            86.6
        ],
        "SAMASTIPUR": [
            "Samastipur",
            25.85,
            85.78
        ],
        "SARAN": [
            "Chhapra",
            25.78,
            84.75
        ],
        "SHEIKHPURA": [
            "Sheikhpura",
            25.14,
            85.86
        ],
        "SHEOHAR": [
            "Sheohar",
            26.52,
            85.29
        ],
        "SITAMARHI": [
            "Sitamarhi",
            26.6,
            85.49
        ],
        "SIWAN": [
            "Siwan",
            26.22,
            84.36
        ],
        "SUPAUL": [
            "Supaul",
            26.12,
            86.6
        ],
        "VAISHALI": [
            "Hajipur",
            25.68,
            85.22
        ]
    },
    "Chhattisgarh": {
        "BALOD": [
            "Balod",
            20.73,
            81.2
        ],
        "BALODA BAZAR": [
            "Baloda Bazar",
            21.66,
            82.16
        ],
        "BALRAMPUR": [
            "Balrampur",
            23.6136,
            83.6167
        ],
        "BASTAR": [
            "Jagdalpur",
            19.07,
            82.03
        ],
        "BEMETARA": [
            "Bemetara",
            21.7,
            81.55
        ],
        "BIJAPUR": [
            "Bijapur",
            18.7946,
            80.8166
        ],
        "BILASPUR": [
            "Bilaspur",
            22.0797,
            82.1409
        ],
        "DANTEWADA": [
            "Dantewada",
            18.9,
            81.35
        ],
        "DHAMTARI": [
            "Dhamtari",
            20.71,
            81.55
        ],
        "DURG": [
            "Durg",
            21.19,
            81.28
        ],
        "GARIYABAND": [
            "Gariyaband",
            20.96,
            82.06
        ],
        "JANJGIR-CHAMPA": [
            "Janjgir",
            22.01,
            82.57
        ],
        "JASHPUR": [
            "Jashpur Nagar",
            22.88,
            84.14
        ],
        "KABIRDHAM": [
            "Kawardha",
            22.01,
            81.24
        ],
        "KANKER": [
            "Kanker",
            20.27,
            81.49
        ],
        "KONDAGAON": [
            "Kondagaon",
            19.6,
            81.67
        ],
        "KORBA": [
            "Korba",
            22.35,
            82.68
        ],
        "KORIYA": [
            "Baikunthpur",
            23.25,
            82.55
        ],
        "KOREA": [
            "Baikunthpur",
            23.25,
            82.55
        ],
        "MAHASAMUND": [
            "Mahasamund",
            21.11,
            82.1
        ],
        "MUNGELI": [
            "Mungeli",
            22.07,
            81.69
        ],
        "NARAYANPUR": [
            "Narayanpur",
            19.72,
            81.25
        ],
        "RAIGARH": [
            "Raigarh",
            21.8974,
            83.395
        ],
        "RAIPUR": [
            "Raipur",
            21.2514,
            81.6296
        ],
        "RAJNANDGAON": [
            "Rajnandgaon",
            21.1,
            81.03
        ],
        "SUKMA": [
            "Sukma",
            18.4,
            81.67
        ],
        "SURAJPUR": [
            "Surajpur",
            23.22,
            82.87
        ],
        "SURGUJA": [
            "Ambikapur",
            23.12,
            83.2
        ]
    },
    "Goa": {
        "NORTH GOA": [
            "Panaji",
            15.4909,
            73.8278
        ],
        "SOUTH GOA": [
            "Margao",
            15.2832,
            73.9862
        ]
    },
    "Gujarat": {
        "AHMADABAD": [
            "Ahmedabad",
            23.0225,
            72.5714
        ],
        "AHMEDABAD": [
            "Ahmedabad",
            23.0225,
            72.5714
        ],
        "AMRELI": [
            "Amreli",
            21.6,
            71.22
        ],
        "ANAND": [
            "Anand",
            22.56,
            72.95
        ],
        "BANAS KANTHA": [
            "Palanpur",
            24.17,
            72.43
        ],
        "BHARUCH": [
            "Bharuch",
            21.7,
            72.97
        ],
        "BHAVNAGAR": [
            "Bhavnagar",
            21.7645,
            72.1519
        ],
        "DANG": [
            "Ahwa",
            20.76,
            73.68
        ],
        "DOHAD": [
            "Dahod",
            22.8328,
            74.2599
        ],
        "GANDHINAGAR": [
            "Gandhinagar",
            23.2156,
            72.6369
        ],
        "JAMNAGAR": [
            "Jamnagar",
            22.4707,
            70.0577
        ],
        "JUNAGADH": [
            "Junagadh",
            21.5222,
            70.4579
        ],
        "KACHCHH": [
            "Bhuj",
            23.242,
            69.6669
        ],
        "KHEDA": [
            "Kheda",
            22.7522,
            72.6853
        ],
        "MAHESANA": [
            "Mehsana",
            23.6,
            72.4
        ],
        "NARMADA": [
            "Rajpipla",
            21.87,
            73.5
        ],
        "NAVSARI": [
            "Navsari",
            20.95,
            72.93
        ],
        "PANCH MAHALS": [
            "Godhra",
            22.775,
            73.615
        ],
        "PATAN": [
            "Patan",
            23.85,
            72.13
        ],
        "PORBANDAR": [
            "Porbandar",
            21.6417,
            69.6293
        ],
        "RAJKOT": [
            "Rajkot",
            22.3039,
            70.8022
        ],
        "SABAR KANTHA": [
            "Himmatnagar",
            23.6,
            73.0
        ],
        "SURAT": [
            "Surat",
            21.1702,
            72.8311
        ],
        "SURENDRANAGAR": [
            "Surendranagar",
            22.72,
            71.64
        ],
        "TAPI": [
            "Vyara",
            21.12,
            73.4
        ],
        "VADODARA": [
            "Vadodara",
            22.3072,
            73.1812
        ],
        "VALSAD": [
            "Valsad",
            20.61,
            72.93
        ]
    },
    "Haryana": {
        "AMBALA": [
            "Ambala",
            30.3782,
            76.7767
        ],
        "BHIWANI": [
            "Bhiwani",
            28.78,
            76.13
        ],
        "FARIDABAD": [
            "Faridabad",
            28.4089,
            77.3178
        ],
        "FATEHABAD": [
            "Fatehabad",
            29.51,
            75.45
        ],
        "GURGAON": [
            "Gurugram",
            28.4595,
            77.0266
        ],
        "GURUGRAM": [
            "Gurugram",
            28.4595,
            77.0266
        ],
        "HISAR": [
            "Hisar",
            29.1492,
            75.7217
        ],
        "JHAJJAR": [
            "Jhajjar",
            28.61,
            76.65
        ],
        "JIND": [
            "Jind",
            29.32,
            76.32
        ],
        "KAITHAL": [
            "Kaithal",
            29.8,
            76.4
        ],
        "KARNAL": [
            "Karnal",
            29.6857,
            76.9905
        ],
        "KURUKSHETRA": [
            "Kurukshetra",
            29.9695,
            76.8783
        ],
        "MAHENDRAGARH": [
            "Narnaul",
            28.04,
            76.11
        ],
        "MEWAT": [
            "Nuh",
            28.1098,
            77.0129
        ],
        "PALWAL": [
            "Palwal",
            28.14,
            77.33
        ],
        "PANCHKULA": [
            "Panchkula",
            30.6942,
            76.8606
        ],
        "PANIPAT": [
            "Panipat",
            29.3909,
            76.9635
        ],
        "REWARI": [
            "Rewari",
            28.18,
            76.62
        ],
        "ROHTAK": [
            "Rohtak",
            28.8955,
            76.6066
        ],
        "SIRSA": [
            "Sirsa",
            29.53,
            75.03
        ],
        "SONIPAT": [
            "Sonipat",
            28.9931,
            77.0151
        ],
        "YAMUNANAGAR": [
            "Yamunanagar",
            30.129,
            77.2674
        ]
    },
    "Himachal Pradesh": {
        "BILASPUR": [
            "Bilaspur",
            31.3325,
            76.7597
        ],
        "CHAMBA": [
            "Chamba",
            32.5534,
            76.1258
        ],
        "HAMIRPUR": [
            "Hamirpur",
            31.6862,
            76.5213
        ],
        "KANGRA": [
            "Dharamshala",
            32.219,
            76.3234
        ],
        "KINNAUR": [
            "Reckong Peo",
            31.54,
            78.27
        ],
        "KULLU": [
            "Kullu",
            31.9579,
            77.1095
        ],
        "LAHUL AND SPITI": [
            "Keylong",
            32.571,
            77.032
        ],
        "MANDI": [
            "Mandi",
            31.7087,
            76.932
        ],
        "SHIMLA": [
            "Shimla",
            31.1048,
            77.1734
        ],
        "SIRMAUR": [
            "Nahan",
            30.56,
            77.3
        ],
        "SOLAN": [
            "Solan",
            30.9045,
            77.0967
        ],
        "UNA": [
            "Una",
            31.4685,
            76.2708
        ]
    },
    "Jammu and Kashmir": {
        "ANANTNAG": [
            "Anantnag",
            33.7311,
            75.1522
        ],
        "BADGAM": [
            "Budgam",
            34.015,
            74.72
        ],
        "BANDIPORA": [
            "Bandipora",
            34.42,
            74.65
        ],
        "BARAMULLA": [
            "Baramulla",
            34.2,
            74.34
        ],
        "DODA": [
            "Doda",
            33.14,
            75.54
        ],
        "GANDERBAL": [
            "Ganderbal",
            34.22,
            74.78
        ],
        "JAMMU": [
            "Jammu",
            32.7266,
            74.857
        ],
        "KATHUA": [
            "Kathua",
            32.37,
            75.52
        ],
        "KISHTWAR": [
            "Kishtwar",
            33.31,
            75.76
        ],
        "KULGAM": [
            "Kulgam",
            33.64,
            75.02
        ],
        "KUPWARA": [
            "Kupwara",
            34.53,
            74.25
        ],
        "POONCH": [
            "Poonch",
            33.77,
            74.1
        ],
        "PULWAMA": [
            "Pulwama",
            33.87,
            74.9
        ],
        "PUNCH": [
            "Poonch",
            33.77,
            74.1
        ],
        "RAJAURI": [
            "Rajouri",
            33.38,
            74.3
        ],
        "RAMBAN": [
            "Ramban",
            33.24,
            75.24
        ],
        "REASI": [
            "Reasi",
            33.08,
            74.83
        ],
        "SAMBA": [
            "Samba",
            32.56,
            75.12
        ],
        "SHOPIAN": [
            "Shopian",
            33.72,
            74.83
        ],
        "SHUPIYAN": [
            "Shopian",
            33.72,
            74.83
        ],
        "SRINAGAR": [
            "Srinagar",
            34.0837,
            74.7973
        ],
        "UDHAMPUR": [
            "Udhampur",
            32.93,
            75.14
        ]
    },
    "Jharkhand": {
        "BOKARO": [
            "Bokaro Steel City",
            23.6693,
            86.1511
        ],
        "CHATRA": [
            "Chatra",
            24.21,
            84.87
        ],
        "DEOGHAR": [
            "Deoghar",
            24.4826,
            86.7
        ],
        "DHANBAD": [
            "Dhanbad",
            23.7957,
            86.4304
        ],
        "DUMKA": [
            "Dumka",
            24.27,
            87.25
        ],
        "EAST SINGHBUM": [
            "Jamshedpur",
            22.8046,
            86.2029
        ],
        "EAST SINGHBHUM": [
            "Jamshedpur",
            22.8046,
            86.2029
        ],
        "GARHWA": [
            "Garhwa",
            24.16,
            83.81
        ],
        "GIRIDIH": [
            "Giridih",
            24.18,
            86.3
        ],
        "GODDA": [
            "Godda",
            24.83,
            87.21
        ],
        "GUMLA": [
            "Gumla",
            23.04,
            84.54
        ],
        "HAZARIBAGH": [
            "Hazaribagh",
            23.9961,
            85.3637
        ],
        "JAMTARA": [
            "Jamtara",
            23.96,
            86.8
        ],
        "KHUNTI": [
            "Khunti",
            23.07,
            85.28
        ],
        "KODERMA": [
            "Koderma",
            24.47,
            85.59
        ],
        "LATEHAR": [
            "Latehar",
            23.74,
            84.5
        ],
        "LOHARDAGA": [
            "Lohardaga",
            23.44,
            84.68
        ],
        "PAKUR": [
            "Pakur",
            24.63,
            87.85
        ],
        "PALAMU": [
            "Daltonganj",
            24.03,
            84.07
        ],
        "RAMGARH": [
            "Ramgarh",
            23.63,
            85.52
        ],
        "RANCHI": [
            "Ranchi",
            23.3441,
            85.3096
        ],
        "SAHEBGANJ": [
            "Sahibganj",
            25.25,
            87.65
        ],
        "SAHIBGANJ": [
            "Sahibganj",
            25.25,
            87.65
        ],
        "SARAIKELA KHARSAWAN": [
            "Seraikela",
            22.7,
            85.93
        ],
        "SARAIKELA-KHARSAWAN": [
            "Seraikela",
            22.7,
            85.93
        ],
        "SIMDEGA": [
            "Simdega",
            22.61,
            84.5
        ],
        "WEST SINGHBHUM": [
            "Chaibasa",
            22.55,
            85.81
        ]
    },
    "Karnataka": {
        "BAGALKOT": [
            "Bagalkote",
            16.1691,
            75.6615
        ],
        "BANGALORE RURAL": [
            "Bengaluru Rural",
            13.0674,
            77.495
        ],
        "BELGAUM": [
            "Belagavi",
            15.8497,
            74.4977
        ],
        "BELLARY": [
            "Ballari",
            15.1394,
            76.9214
        ],
        "BENGALURU URBAN": [
            "Bengaluru",
            12.9716,
            77.5946
        ],
        "BIDAR": [
            "Bidar",
            17.9104,
            77.5199
        ],
        "BIJAPUR": [
            "Vijayapura",
            16.8302,
            75.71
        ],
        "CHAMARAJANAGAR": [
            "Chamarajanagar",
            11.9261,
            76.9437
        ],
        "CHIKBALLAPUR": [
            "Chikkaballapura",
            13.4355,
            77.7275
        ],
        "CHIKMAGALUR": [
            "Chikkamagaluru",
            13.3161,
            75.772
        ],
        "CHITRADURGA": [
            "Chitradurga",
            14.2251,
            76.398
        ],
        "DAKSHIN KANNAD": [
            "Mangaluru",
            12.9141,
            74.856
        ],
        "DAVANGERE": [
            "Davanagere",
            14.4644,
            75.9218
        ],
        "DHARWAD": [
            "Dharwad",
            15.4589,
            75.0078
        ],
        "GADAG": [
            "Gadag",
            15.4316,
            75.6355
        ],
        "GULBARGA": [
            "Kalaburagi",
            17.3297,
            76.8343
        ],
        "HASSAN": [
            "Hassan",
            13.0033,
            76.1004
        ],
        "HAVERI": [
            "Haveri",
            14.7966,
            75.3991
        ],
        "KODAGU": [
            "Madikeri",
            12.4244,
            75.7382
        ],
        "KOLAR": [
            "Kolar",
            13.1367,
            78.1291
        ],
        "KOPPAL": [
            "Koppal",
            15.347,
            76.1554
        ],
        "MANDYA": [
            "Mandya",
            12.5218,
            76.8951
        ],
        "MYSORE": [
            "Mysuru",
            12.2958,
            76.6394
        ],
        "RAICHUR": [
            "Raichur",
            16.2076,
            77.3463
        ],
        "SHIMOGA": [
            "Shivamogga",
            13.9299,
            75.5681
        ],
        "TUMKUR": [
            "Tumakuru",
            13.3379,
            77.1173
        ],
        "UDUPI": [
            "Udupi",
            13.3409,
            74.7421
        ],
        "UTTAR KANNAD": [
            "Karwar",
            14.8135,
            74.1298
        ],
        "YADGIR": [
            "Yadgir",
            16.7701,
            77.1376
        ]
    },
    "Kerala": {
        "ALAPPUZHA": [
            "Alappuzha",
            9.4981,
            76.3388
        ],
        "ERNAKULAM": [
            "Kochi",
            9.9312,
            76.2673
        ],
        "IDUKKI": [
            "Painavu",
            9.85,
            76.94
        ],
        "KANNUR": [
            "Kannur",
            11.8745,
            75.3704
        ],
        "KASARAGOD": [
            "Kasaragod",
            12.5,
            74.99
        ],
        "KOLLAM": [
            "Kollam",
            8.8932,
            76.6141
        ],
        "KOTTAYAM": [
            "Kottayam",
            9.5916,
            76.5222
        ],
        "KOZHIKODE": [
            "Kozhikode",
            11.2588,
            75.7804
        ],
        "MALAPPURAM": [
            "Malappuram",
            11.073,
            76.074
        ],
        "PALAKKAD": [
            "Palakkad",
            10.7867,
            76.6548
        ],
        "PATHANAMTHITTA": [
            "Pathanamthitta",
            9.2648,
            76.787
        ],
        "THIRUVANANTHAPURAM": [
            "Thiruvananthapuram",
            8.5241,
            76.9366
        ],
        "THRISSUR": [
            "Thrissur",
            10.5276,
            76.2144
        ],
        "WAYANAD": [
            "Kalpetta",
            11.605,
            76.083
        ]
    },
    "Madhya Pradesh": {
        "AGAR MALWA": [
            "Agar",
            23.71,
            76.01
        ],
        "ALIRAJPUR": [
            "Alirajpur",
            22.3,
            74.35
        ],
        "ANUPPUR": [
            "Anuppur",
            23.1,
            81.69
        ],
        "ASHOKNAGAR": [
            "Ashoknagar",
            24.58,
            77.73
        ],
        "BALAGHAT": [
            "Balaghat",
            21.8,
            80.18
        ],
        "BARWANI": [
            "Barwani",
            22.03,
            74.9
        ],
        "BETUL": [
            "Betul",
            21.9,
            77.9
        ],
        "BHIND": [
            "Bhind",
            26.56,
            78.78
        ],
        "BHOPAL": [
            "Bhopal",
            23.2599,
            77.4126
        ],
        "BURHANPUR": [
            "Burhanpur",
            21.3,
            76.23
        ],
        "CHHATARPUR": [
            "Chhatarpur",
            24.92,
            79.58
        ],
        "CHHINDWARA": [
            "Chhindwara",
            22.06,
            78.94
        ],
        "DAMOH": [
            "Damoh",
            23.83,
            79.44
        ],
        "DATIA": [
            "Datia",
            25.67,
            78.46
        ],
        "DEWAS": [
            "Dewas",
            22.97,
            76.06
        ],
        "DHAR": [
            "Dhar",
            22.6,
            75.3
        ],
        "DINDORI": [
            "Dindori",
            22.95,
            81.08
        ],
        "GUNA": [
            "Guna",
            24.65,
            77.32
        ],
        "GWALIOR": [
            "Gwalior",
            26.2183,
            78.1828
        ],
        "HARDA": [
            "Harda",
            22.33,
            77.1
        ],
        "HOSHANGABAD": [
            "Narmadapuram",
            22.75,
            77.72
        ],
        "INDORE": [
            "Indore",
            22.7196,
            75.8577
        ],
        "JABALPUR": [
            "Jabalpur",
            23.1815,
            79.9864
        ],
        "JHABUA": [
            "Jhabua",
            22.77,
            74.6
        ],
        "KATNI": [
            "Katni",
            23.83,
            80.4
        ],
        "KHANDWA": [
            "Khandwa",
            21.83,
            76.35
        ],
        "KHARGONE": [
            "Khargone",
            21.82,
            75.61
        ],
        "MANDLA": [
            "Mandla",
            22.6,
            80.38
        ],
        "MANDSAUR": [
            "Mandsaur",
            24.07,
            75.07
        ],
        "MORENA": [
            "Morena",
            26.5,
            78.0
        ],
        "NARSINGHPUR": [
            "Narsinghpur",
            22.95,
            79.2
        ],
        "NEEMUCH": [
            "Neemuch",
            24.47,
            74.87
        ],
        "PANNA": [
            "Panna",
            24.72,
            80.2
        ],
        "RAISEN": [
            "Raisen",
            23.33,
            77.78
        ],
        "RAJGARH": [
            "Rajgarh",
            24.01,
            76.73
        ],
        "RATLAM": [
            "Ratlam",
            23.33,
            75.04
        ],
        "REWA": [
            "Rewa",
            24.53,
            81.3
        ],
        "SAGAR": [
            "Sagar",
            23.83,
            78.74
        ],
        "SATNA": [
            "Satna",
            24.58,
            80.83
        ],
        "SEHORE": [
            "Sehore",
            23.2,
            77.08
        ],
        "SEONI": [
            "Seoni",
            22.08,
            79.57
        ],
        "SHAHDOL": [
            "Shahdol",
            23.28,
            81.35
        ],
        "SHAJAPUR": [
            "Shajapur",
            23.43,
            76.28
        ],
        "SHEOPUR": [
            "Sheopur",
            25.67,
            76.7
        ],
        "SHIVPURI": [
            "Shivpuri",
            25.43,
            77.65
        ],
        "SIDHI": [
            "Sidhi",
            24.42,
            81.88
        ],
        "SINGRAULI": [
            "Waidhan",
            24.2,
            82.67
        ],
        "TIKAMGARH": [
            "Tikamgarh",
            24.74,
            78.83
        ],
        "UJJAIN": [
            "Ujjain",
            23.1765,
            75.7885
        ],
        "UMARIA": [
            "Umaria",
            23.52,
            80.83
        ],
        "VIDISHA": [
            "Vidisha",
            23.53,
            77.82
        ]
    },
    "Maharashtra": {
        "AHMEDNAGAR": [
            "Ahilyanagar",
            19.0948,
            74.748
        ],
        "AKOLA": [
            "Akola",
            20.7002,
            77.0082
        ],
        "AMRAVATI": [
            "Amravati",
            20.9374,
            77.7796
        ],
        "AURANGABAD": [
            "Chhatrapati Sambhajinagar",
            19.8762,
            75.3433
        ],
        "BEED": [
            "Beed",
            18.9894,
            75.7601
        ],
        "BHANDARA": [
            "Bhandara",
            21.1667,
            79.65
        ],
        "BULDHANA": [
            "Buldhana",
            20.5292,
            76.1844
        ],
        "CHANDRAPUR": [
            "Chandrapur",
            19.9615,
            79.2961
        ],
        "DHULE": [
            "Dhule",
            20.9042,
            74.7749
        ],
        "GADCHIROLI": [
            "Gadchiroli",
            20.1809,
            80.0
        ],
        "GONDIA": [
            "Gondia",
            21.4624,
            80.1961
        ],
        "HINGOLI": [
            "Hingoli",
            19.7196,
            77.1472
        ],
        "JALGAON": [
            "Jalgaon",
            21.0077,
            75.5626
        ],
        "JALNA": [
            "Jalna",
            19.8347,
            75.8816
        ],
        "KOLHAPUR": [
            "Kolhapur",
            16.705,
            74.2433
        ],
        "LATUR": [
            "Latur",
            18.4088,
            76.5604
        ],
        "MUMBAI": [
            "Mumbai",
            18.922,
            72.8347
        ],
        "MUMBAI SUBURBAN": [
            "Bandra",
            19.0596,
            72.8295
        ],
        "NAGPUR": [
            "Nagpur",
            21.1458,
            79.0882
        ],
        "NANDED": [
            "Nanded",
            19.1383,
            77.321
        ],
        "NANDURBAR": [
            "Nandurbar",
            21.3697,
            74.2384
        ],
        "NASHIK": [
            "Nashik",
            19.9975,
            73.7898
        ],
        "OSMANABAD": [
            "Dharashiv",
            18.1861,
            76.0419
        ],
        "PALGHAR": [
            "Palghar",
            19.6967,
            72.7699
        ],
        "PARBHANI": [
            "Parbhani",
            19.2686,
            76.7744
        ],
        "PUNE": [
            "Pune",
            18.5204,
            73.8567
        ],
        "RAIGAD": [
            "Alibag",
            18.5158,
            73.1822
        ],
        "RATNAGIRI": [
            "Ratnagiri",
            16.9902,
            73.312
        ],
        "SANGLI": [
            "Sangli",
            16.8524,
            74.5815
        ],
        "SATARA": [
            "Satara",
            17.6805,
            74.0183
        ],
        "SINDHUDURG": [
            "Oros",
            16.1158,
            73.6937
        ],
        "SOLAPUR": [
            "Solapur",
            17.6599,
            75.9064
        ],
        "THANE": [
            "Thane",
            19.2183,
            72.9781
        ],
        "WARDHA": [
            "Wardha",
            20.7453,
            78.6022
        ],
        "WASHIM": [
            "Washim",
            20.111,
            77.1342
        ],
        "YAVATMAL": [
            "Yavatmal",
            20.3888,
            78.1204
        ]
    },
    "Manipur": {
        "CHURACHANDPUR": [
            "Churachandpur",
            24.3333,
            93.6667
        ]
    },
    "Meghalaya": {
        "EAST GARO HILLS": [
            "Williamnagar",
            25.596,
            90.584
        ],
        "EAST JAINTIA HILLS": [
            "Khliehriat",
            25.35,
            92.37
        ],
        "EAST KHASI HILLS": [
            "Shillong",
            25.5788,
            91.8933
        ],
        "NORTH GARO HILLS": [
            "Resubelpara",
            25.9,
            90.6
        ],
        "RI BHOI": [
            "Nongpoh",
            25.9,
            91.88
        ],
        "SOUTH GARO HILLS": [
            "Baghmara",
            25.2,
            90.63
        ],
        "SOUTH WEST GARO HILLS": [
            "Ampati",
            25.46,
            89.93
        ],
        "SOUTH WEST KHASI HILLS": [
            "Mawkyrwat",
            25.36,
            91.45
        ],
        "WEST GARO HILLS": [
            "Tura",
            25.51,
            90.22
        ],
        "WEST JAINTIA HILLS": [
            "Jowai",
            25.45,
            92.2
        ],
        "WEST KHASI HILLS": [
            "Nongstoin",
            25.52,
            91.27
        ]
    },
    "Mizoram": {
        "AIZAWL": [
            "Aizawl",
            23.7271,
            92.7176
        ],
        "CHAMPHAI": [
            "Champhai",
            23.47,
            93.33
        ],
        "KOLASIB": [
            "Kolasib",
            24.23,
            92.68
        ],
        "LAWNGTLAI": [
            "Lawngtlai",
            22.53,
            92.89
        ],
        "LUNGLEI": [
            "Lunglei",
            22.89,
            92.74
        ],
        "MAMIT": [
            "Mamit",
            23.93,
            92.49
        ],
        "SAIHA": [
            "Siaha",
            22.49,
            92.98
        ],
        "SERCHHIP": [
            "Serchhip",
            23.31,
            92.85
        ]
    },
    "Nagaland": {
        "DIMAPUR": [
            "Dimapur",
            25.9095,
            93.7265
        ],
        "KIPHIRE": [
            "Kiphire",
            25.87,
            94.78
        ],
        "KOHIMA": [
            "Kohima",
            25.6751,
            94.1086
        ],
        "LONGLENG": [
            "Longleng",
            26.47,
            94.81
        ],
        "MOKOKCHUNG": [
            "Mokokchung",
            26.32,
            94.52
        ],
        "MON": [
            "Mon",
            26.75,
            95.05
        ],
        "PEREN": [
            "Peren",
            25.51,
            93.74
        ],
        "PHEK": [
            "Phek",
            25.68,
            94.48
        ],
        "TUENSANG": [
            "Tuensang",
            26.28,
            94.83
        ],
        "WOKHA": [
            "Wokha",
            26.1,
            94.27
        ],
        "ZUNHEBOTO": [
            "Zunheboto",
            26.01,
            94.52
        ]
    },
    "Odisha": {
        "ANUGUL": [
            "Angul",
            20.84,
            85.1
        ],
        "BALANGIR": [
            "Balangir",
            20.72,
            83.48
        ],
        "BALESHWAR": [
            "Baleshwar",
            21.4934,
            86.9135
        ],
        "BARGARH": [
            "Bargarh",
            21.33,
            83.62
        ],
        "BHADRAK": [
            "Bhadrak",
            21.06,
            86.5
        ],
        "BOUDH": [
            "Boudh",
            20.84,
            84.32
        ],
        "CUTTACK": [
            "Cuttack",
            20.4625,
            85.8828
        ],
        "DEOGARH": [
            "Debagarh",
            21.53,
            84.73
        ],
        "DHENKANAL": [
            "Dhenkanal",
            20.67,
            85.6
        ],
        "GAJAPATI": [
            "Paralakhemundi",
            18.78,
            84.09
        ],
        "GANJAM": [
            "Chhatrapur",
            19.35,
            84.99
        ],
        "JAGATSINGHAPUR": [
            "Jagatsinghpur",
            20.26,
            86.17
        ],
        "JAJAPUR": [
            "Jajpur",
            20.85,
            86.33
        ],
        "JHARSUGUDA": [
            "Jharsuguda",
            21.85,
            84.01
        ],
        "KALAHANDI": [
            "Bhawanipatna",
            19.9,
            83.17
        ],
        "KANDHAMAL": [
            "Phulbani",
            20.47,
            84.23
        ],
        "KENDRAPARA": [
            "Kendrapara",
            20.5,
            86.42
        ],
        "KENDUJHAR": [
            "Kendujhar",
            21.63,
            85.58
        ],
        "KHORDHA": [
            "Bhubaneswar",
            20.2961,
            85.8245
        ],
        "KORAPUT": [
            "Koraput",
            18.81,
            82.71
        ],
        "MALKANGIRI": [
            "Malkangiri",
            18.35,
            81.9
        ],
        "MAYURBHANJ": [
            "Baripada",
            21.93,
            86.72
        ],
        "NABARANGPUR": [
            "Nabarangpur",
            19.23,
            82.55
        ],
        "NAYAGARH": [
            "Nayagarh",
            20.13,
            85.1
        ],
        "NUAPADA": [
            "Nuapada",
            20.83,
            82.52
        ],
        "PURI": [
            "Puri",
            19.8135,
            85.8312
        ],
        "RAYAGADA": [
            "Rayagada",
            19.17,
            83.42
        ],
        "SAMBALPUR": [
            "Sambalpur",
            21.4669,
            83.9812
        ],
        "SONEPUR": [
            "Subarnapur",
            20.84,
            83.92
        ],
        "SUNDARGARH": [
            "Sundargarh",
            22.12,
            84.03
        ]
    },
    "Puducherry": {
        "KARAIKAL": [
            "Karaikal",
            10.9254,
            79.838
        ],
        "PONDICHERRY": [
            "Puducherry",
            11.9416,
            79.8083
        ]
    },
    "Punjab": {
        "AMRITSAR": [
            "Amritsar",
            31.634,
            74.8723
        ],
        "BARNALA": [
            "Barnala",
            30.38,
            75.55
        ],
        "BATHINDA": [
            "Bathinda",
            30.211,
            74.9455
        ],
        "FARIDKOT": [
            "Faridkot",
            30.67,
            74.76
        ],
        "FATEHGARH SAHIB": [
            "Fatehgarh Sahib",
            30.65,
            76.4
        ],
        "FAZILKA": [
            "Fazilka",
            30.4,
            74.03
        ],
        "FIROZEPUR": [
            "Ferozepur",
            30.9237,
            74.6119
        ],
        "GURDASPUR": [
            "Gurdaspur",
            32.04,
            75.4
        ],
        "HOSHIARPUR": [
            "Hoshiarpur",
            31.53,
            75.92
        ],
        "JALANDHAR": [
            "Jalandhar",
            31.326,
            75.5762
        ],
        "KAPURTHALA": [
            "Kapurthala",
            31.38,
            75.38
        ],
        "LUDHIANA": [
            "Ludhiana",
            30.901,
            75.8573
        ],
        "MANSA": [
            "Mansa",
            29.98,
            75.38
        ],
        "MOGA": [
            "Moga",
            30.82,
            75.17
        ],
        "MUKTSAR": [
            "Sri Muktsar Sahib",
            30.48,
            74.52
        ],
        "NAWANSHAHR": [
            "Shahid Bhagat Singh Nagar",
            31.13,
            76.12
        ],
        "PATHANKOT": [
            "Pathankot",
            32.27,
            75.65
        ],
        "PATIALA": [
            "Patiala",
            30.3398,
            76.3869
        ],
        "RUPNAGAR": [
            "Rupnagar",
            30.9664,
            76.5331
        ],
        "S.A.S NAGAR": [
            "Mohali",
            30.7046,
            76.7179
        ],
        "SANGRUR": [
            "Sangrur",
            30.25,
            75.84
        ],
        "TARN TARAN": [
            "Tarn Taran",
            31.45,
            74.93
        ]
    },
    "Rajasthan": {
        "AJMER": [
            "Ajmer",
            26.4499,
            74.6399
        ],
        "ALWAR": [
            "Alwar",
            27.553,
            76.6346
        ],
        "BANSWARA": [
            "Banswara",
            23.55,
            74.45
        ],
        "BARAN": [
            "Baran",
            25.1,
            76.51
        ],
        "BARMER": [
            "Barmer",
            25.75,
            71.39
        ],
        "BHARATPUR": [
            "Bharatpur",
            27.217,
            77.4895
        ],
        "BHILWARA": [
            "Bhilwara",
            25.35,
            74.63
        ],
        "BIKANER": [
            "Bikaner",
            28.0229,
            73.3119
        ],
        "BUNDI": [
            "Bundi",
            25.44,
            75.64
        ],
        "CHITTORGARH": [
            "Chittorgarh",
            24.8887,
            74.6269
        ],
        "CHURU": [
            "Churu",
            28.3,
            74.97
        ],
        "DAUSA": [
            "Dausa",
            26.89,
            76.34
        ],
        "DHOLPUR": [
            "Dholpur",
            26.7,
            77.89
        ],
        "DUNGARPUR": [
            "Dungarpur",
            23.84,
            73.71
        ],
        "GANGANAGAR": [
            "Sri Ganganagar",
            29.92,
            73.88
        ],
        "HANUMANGARH": [
            "Hanumangarh",
            29.58,
            74.32
        ],
        "JAIPUR": [
            "Jaipur",
            26.9124,
            75.7873
        ],
        "JAISALMER": [
            "Jaisalmer",
            26.9157,
            70.9083
        ],
        "JALORE": [
            "Jalore",
            25.35,
            72.62
        ],
        "JHALAWAR": [
            "Jhalawar",
            24.6,
            76.16
        ],
        "JHUNJHUNU": [
            "Jhunjhunu",
            28.13,
            75.4
        ],
        "JODHPUR": [
            "Jodhpur",
            26.2389,
            73.0243
        ],
        "KARAULI": [
            "Karauli",
            26.5,
            77.02
        ],
        "KOTA": [
            "Kota",
            25.2138,
            75.8648
        ],
        "NAGAUR": [
            "Nagaur",
            27.2,
            73.74
        ],
        "PALI": [
            "Pali",
            25.77,
            73.32
        ],
        "PRATAPGARH": [
            "Pratapgarh",
            24.0322,
            74.7811
        ],
        "RAJSAMAND": [
            "Rajsamand",
            25.07,
            73.88
        ],
        "SAWAI MADHOPUR": [
            "Sawai Madhopur",
            26.0,
            76.35
        ],
        "SIKAR": [
            "Sikar",
            27.61,
            75.14
        ],
        "SIROHI": [
            "Sirohi",
            24.88,
            72.86
        ],
        "TONK": [
            "Tonk",
            26.16,
            75.79
        ],
        "UDAIPUR": [
            "Udaipur",
            24.5854,
            73.7125
        ]
    },
    "Tamil Nadu": {
        "ARIYALUR": [
            "Ariyalur",
            11.14,
            79.08
        ],
        "COIMBATORE": [
            "Coimbatore",
            11.0168,
            76.9558
        ],
        "CUDDALORE": [
            "Cuddalore",
            11.75,
            79.77
        ],
        "DHARMAPURI": [
            "Dharmapuri",
            12.13,
            78.16
        ],
        "DINDIGUL": [
            "Dindigul",
            10.36,
            77.98
        ],
        "ERODE": [
            "Erode",
            11.341,
            77.7172
        ],
        "KANCHIPURAM": [
            "Kanchipuram",
            12.8342,
            79.7036
        ],
        "KANNIYAKUMARI": [
            "Nagercoil",
            8.1833,
            77.4119
        ],
        "KANYAKUMARI": [
            "Nagercoil",
            8.1833,
            77.4119
        ],
        "KARUR": [
            "Karur",
            10.96,
            78.08
        ],
        "KRISHNAGIRI": [
            "Krishnagiri",
            12.53,
            78.22
        ],
        "MADURAI": [
            "Madurai",
            9.9252,
            78.1198
        ],
        "NAGAPATTINAM": [
            "Nagapattinam",
            10.77,
            79.84
        ],
        "NAMAKKAL": [
            "Namakkal",
            11.22,
            78.17
        ],
        "PERAMBALUR": [
            "Perambalur",
            11.23,
            78.88
        ],
        "PUDUKKOTTAI": [
            "Pudukkottai",
            10.38,
            78.82
        ],
        "RAMANATHAPURAM": [
            "Ramanathapuram",
            9.37,
            78.83
        ],
        "SALEM": [
            "Salem",
            11.6643,
            78.146
        ],
        "SIVAGANGA": [
            "Sivaganga",
            9.85,
            78.48
        ],
        "THANJAVUR": [
            "Thanjavur",
            10.787,
            79.1378
        ],
        "THENI": [
            "Theni",
            10.01,
            77.48
        ],
        "THE NILGIRIS": [
            "Udhagamandalam",
            11.4102,
            76.695
        ],
        "THIRUVALLUR": [
            "Tiruvallur",
            13.14,
            79.91
        ],
        "THIRUVARUR": [
            "Tiruvarur",
            10.77,
            79.64
        ],
        "TIRUCHIRAPPALLI": [
            "Tiruchirappalli",
            10.7905,
            78.7047
        ],
        "TIRUNELVELI": [
            "Tirunelveli",
            8.7139,
            77.7567
        ],
        "TIRUPPUR": [
            "Tiruppur",
            11.1085,
            77.3411
        ],
        "TIRUVANNAMALAI": [
            "Tiruvannamalai",
            12.23,
            79.07
        ],
        "TUTICORIN": [
            "Thoothukudi",
            8.7642,
            78.1348
        ],
        "VELLORE": [
            "Vellore",
            12.9165,
            79.1325
        ],
        "VILLUPURAM": [
            "Viluppuram",
            11.94,
            79.49
        ],
        "VIRUDHUNAGAR": [
            "Virudhunagar",
            9.58,
            77.96
        ]
    },
    "Telangana": {
        "ADILABAD": [
            "Adilabad",
            19.67,
            78.53
        ],
        "KARIMNAGAR": [
            "Karimnagar",
            18.44,
            79.13
        ],
        "KHAMMAM": [
            "Khammam",
            17.25,
            80.15
        ],
        "MAHBUBNAGAR": [
            "Mahabubnagar",
            16.74,
            77.99
        ],
        "MEDAK": [
            "Medak",
            18.05,
            78.27
        ],
        "NALGONDA": [
            "Nalgonda",
            17.05,
            79.27
        ],
        "NIZAMABAD": [
            "Nizamabad",
            18.67,
            78.1
        ],
        "RANGAREDDI": [
            "Shamshabad",
            17.25,
            78.43
        ],
        "WARANGAL": [
            "Warangal",
            17.9689,
            79.5941
        ]
    },
    "Tripura": {
        "DHALAI": [
            "Ambassa",
            23.92,
            91.85
        ],
        "GOMATI": [
            "Udaipur",
            23.53,
            91.49
        ],
        "KHOWAI": [
            "Khowai",
            24.06,
            91.6
        ],
        "NORTH TRIPURA": [
            "Dharmanagar",
            24.37,
            92.17
        ],
        "SEPAHIJALA": [
            "Bishramganj",
            23.63,
            91.35
        ],
        "SOUTH TRIPURA": [
            "Belonia",
            23.25,
            91.45
        ],
        "UNAKOTI": [
            "Kailashahar",
            24.32,
            92.01
        ],
        "WEST TRIPURA": [
            "Agartala",
            23.8315,
            91.2868
        ]
    },
    "Uttar Pradesh": {
        "AGRA": [
            "Agra",
            27.1767,
            78.0081
        ],
        "ALIGARH": [
            "Aligarh",
            27.8974,
            78.088
        ],
        "ALLAHABAD": [
            "Prayagraj",
            25.4358,
            81.8463
        ],
        "AMBEDKAR NAGAR": [
            "Akbarpur",
            26.43,
            82.54
        ],
        "AMETHI": [
            "Gauriganj",
            26.22,
            81.7
        ],
        "AMROHA": [
            "Amroha",
            28.9,
            78.47
        ],
        "AURAIYA": [
            "Auraiya",
            26.47,
            79.51
        ],
        "AZAMGARH": [
            "Azamgarh",
            26.07,
            83.19
        ],
        "BAGHPAT": [
            "Baghpat",
            28.94,
            77.22
        ],
        "BAHRAICH": [
            "Bahraich",
            27.57,
            81.6
        ],
        "BALLIA": [
            "Ballia",
            25.76,
            84.15
        ],
        "BALRAMPUR": [
            "Balrampur",
            27.43,
            82.18
        ],
        "BANDA": [
            "Banda",
            25.48,
            80.34
        ],
        "BARABANKI": [
            "Barabanki",
            26.93,
            81.18
        ],
        "BAREILLY": [
            "Bareilly",
            28.367,
            79.4304
        ],
        "BASTI": [
            "Basti",
            26.8,
            82.76
        ],
        "BIJNOR": [
            "Bijnor",
            29.37,
            78.13
        ],
        "BUDAUN": [
            "Budaun",
            28.04,
            79.12
        ],
        "BULANDSHAHR": [
            "Bulandshahr",
            28.4,
            77.85
        ],
        "CHANDAULI": [
            "Chandauli",
            25.26,
            83.27
        ],
        "CHITRAKOOT": [
            "Chitrakoot",
            25.2,
            80.9
        ],
        "DEORIA": [
            "Deoria",
            26.5,
            83.78
        ],
        "ETAH": [
            "Etah",
            27.56,
            78.67
        ],
        "ETAWAH": [
            "Etawah",
            26.78,
            79.03
        ],
        "FAIZABAD": [
            "Ayodhya",
            26.7922,
            82.1998
        ],
        "FARRUKHABAD": [
            "Fatehgarh",
            27.37,
            79.63
        ],
        "FATEHPUR": [
            "Fatehpur",
            25.93,
            80.81
        ],
        "FIROZABAD": [
            "Firozabad",
            27.15,
            78.4
        ],
        "GAUTAM BUDDHA NAGAR": [
            "Noida",
            28.5355,
            77.391
        ],
        "GHAZIABAD": [
            "Ghaziabad",
            28.6692,
            77.4538
        ],
        "GHAZIPUR": [
            "Ghazipur",
            25.58,
            83.58
        ],
        "GONDA": [
            "Gonda",
            27.13,
            81.96
        ],
        "GORAKHPUR": [
            "Gorakhpur",
            26.7606,
            83.3732
        ],
        "HAMIRPUR": [
            "Hamirpur",
            25.9554,
            80.1518
        ],
        "HAPUR": [
            "Hapur",
            28.73,
            77.78
        ],
        "HARDOI": [
            "Hardoi",
            27.42,
            80.13
        ],
        "HATHRAS": [
            "Hathras",
            27.6,
            78.05
        ],
        "JALAUN": [
            "Orai",
            25.99,
            79.45
        ],
        "JAUNPUR": [
            "Jaunpur",
            25.75,
            82.68
        ],
        "JHANSI": [
            "Jhansi",
            25.4484,
            78.5685
        ],
        "KANNAUJ": [
            "Kannauj",
            27.05,
            79.92
        ],
        "KANPUR DEHAT": [
            "Akbarpur",
            26.4429,
            79.9534
        ],
        "KANPUR NAGAR": [
            "Kanpur",
            26.4499,
            80.3319
        ],
        "KASGANJ": [
            "Kasganj",
            27.81,
            78.65
        ],
        "KAUSHAMBI": [
            "Manjhanpur",
            25.53,
            81.38
        ],
        "KHERI": [
            "Lakhimpur",
            27.95,
            80.78
        ],
        "KUSHI NAGAR": [
            "Padrauna",
            26.9,
            83.98
        ],
        "KUSHINAGAR": [
            "Padrauna",
            26.9,
            83.98
        ],
        "LALITPUR": [
            "Lalitpur",
            24.69,
            78.41
        ],
        "LUCKNOW": [
            "Lucknow",
            26.8467,
            80.9462
        ],
        "MAHARAJGANJ": [
            "Maharajganj",
            27.15,
            83.56
        ],
        "MAHOBA": [
            "Mahoba",
            25.29,
            79.87
        ],
        "MAINPURI": [
            "Mainpuri",
            27.23,
            79.03
        ],
        "MATHURA": [
            "Mathura",
            27.4924,
            77.6737
        ],
        "MAU": [
            "Mau",
            25.94,
            83.56
        ],
        "MEERUT": [
            "Meerut",
            28.9845,
            77.7064
        ],
        "MIRZAPUR": [
            "Mirzapur",
            25.15,
            82.58
        ],
        "MORADABAD": [
            "Moradabad",
            28.8386,
            78.7733
        ],
        "MUZAFFARNAGAR": [
            "Muzaffarnagar",
            29.4727,
            77.7085
        ],
        "PILIBHIT": [
            "Pilibhit",
            28.63,
            79.8
        ],
        "PRATAPGARH": [
            "Pratapgarh",
            25.9229,
            81.9984
        ],
        "RAE BARELI": [
            "Raebareli",
            26.22,
            81.24
        ],
        "RAEBARELI": [
            "Raebareli",
            26.22,
            81.24
        ],
        "RAMPUR": [
            "Rampur",
            28.81,
            79.03
        ],
        "SAHARANPUR": [
            "Saharanpur",
            29.9679,
            77.546
        ],
        "SAMBHAL": [
            "Sambhal",
            28.58,
            78.57
        ],
        "SANT KABEER NAGAR": [
            "Khalilabad",
            26.78,
            83.07
        ],
        "SANT RAVIDAS NAGAR": [
            "Bhadohi",
            25.42,
            82.57
        ],
        "SHAHJAHANPUR": [
            "Shahjahanpur",
            27.88,
            79.91
        ],
        "SHAMLI": [
            "Shamli",
            29.45,
            77.31
        ],
        "SHRAVASTI": [
            "Bhinga",
            27.7,
            81.93
        ],
        "SIDDHARTH NAGAR": [
            "Navgarh",
            27.3,
            83.1
        ],
        "SITAPUR": [
            "Sitapur",
            27.57,
            80.68
        ],
        "SONBHADRA": [
            "Robertsganj",
            24.69,
            83.07
        ],
        "SULTANPUR": [
            "Sultanpur",
            26.26,
            82.07
        ],
        "UNNAO": [
            "Unnao",
            26.55,
            80.49
        ],
        "VARANASI": [
            "Varanasi",
            25.3176,
            82.9739
        ]
    },
    "Uttarakhand": {
        "ALMORA": [
            "Almora",
            29.62,
            79.67
        ],
        "BAGESHWAR": [
            "Bageshwar",
            29.84,
            79.77
        ],
        "CHAMOLI": [
            "Gopeshwar",
            30.41,
            79.33
        ],
        "CHAMPAWAT": [
            "Champawat",
            29.33,
            80.1
        ],
        "DEHRADUN": [
            "Dehradun",
            30.3165,
            78.0322
        ],
        "HARIDWAR": [
            "Haridwar",
            29.9457,
            78.1642
        ],
        "NAINITAL": [
            "Nainital",
            29.3803,
            79.4636
        ],
        "PAURI GARHWAL": [
            "Pauri",
            30.15,
            78.78
        ],
        "PITHORAGARH": [
            "Pithoragarh",
            29.58,
            80.22
        ],
        "RUDRA PRAYAG": [
            "Rudraprayag",
            30.28,
            78.98
        ],
        "RUDRAPRAYAG": [
            "Rudraprayag",
            30.28,
            78.98
        ],
        "TEHRI GARHWAL": [
            "New Tehri",
            30.38,
            78.48
        ],
        "UDAM SINGH NAGAR": [
            "Rudrapur",
            28.98,
            79.4
        ],
        "UTTAR KASHI": [
            "Uttarkashi",
            30.73,
            78.45
        ]
    },
    "West Bengal": {
        "24 PARAGANAS NORTH": [
            "Barasat",
            22.7214,
            88.4816
        ],
        "24 PARAGANAS SOUTH": [
            "Alipore",
            22.1868,
            88.423
        ],
        "BANKURA": [
            "Bankura",
            23.2324,
            87.0715
        ],
        "BARDHAMAN": [
            "Bardhaman",
            23.2324,
            87.8615
        ],
        "BIRBHUM": [
            "Suri",
            23.9054,
            87.5246
        ],
        "COOCHBEHAR": [
            "Cooch Behar",
            26.3239,
            89.451
        ],
        "DARJEELING": [
            "Darjeeling",
            27.041,
            88.2663
        ],
        "DINAJPUR DAKSHIN": [
            "Balurghat",
            25.2215,
            88.7665
        ],
        "DINAJPUR UTTAR": [
            "Raiganj",
            25.6255,
            88.1256
        ],
        "HOOGHLY": [
            "Chinsurah",
            22.9067,
            88.3965
        ],
        "HOWRAH": [
            "Howrah",
            22.5958,
            88.2636
        ],
        "JALPAIGURI": [
            "Jalpaiguri",
            26.5414,
            88.7196
        ],
        "MALDAH": [
            "English Bazar",
            25.0108,
            88.1411
        ],
        "MEDINIPUR EAST": [
            "Tamluk",
            22.2982,
            87.922
        ],
        "MEDINIPUR WEST": [
            "Midnapore",
            22.4257,
            87.3199
        ],
        "MURSHIDABAD": [
            "Baharampur",
            24.1759,
            88.2802
        ],
        "NADIA": [
            "Krishnanagar",
            23.471,
            88.5565
        ],
        "PURULIA": [
            "Purulia",
            23.3321,
            86.3652
        ]
    },
    "Chandigarh": {
        "CHANDIGARH": [
            "Chandigarh",
            30.7333,
            76.7794
        ]
    },
    "Dadra and Nagar Haveli and Daman and Diu": {
        "DAMAN": [
            "Daman",
            20.4283,
            72.8397
        ],
        "DIU": [
            "Diu",
            20.7144,
            70.9874
        ],
        "DADRA AND NAGAR HAVELI": [
            "Silvassa",
            20.2763,
            73.0083
        ],
        "SILVASSA": [
            "Silvassa",
            20.2763,
            73.0083
        ]
    },
    "Delhi": {
        "CENTRAL DELHI": [
            "Central Delhi",
            28.6448,
            77.2167
        ],
        "EAST DELHI": [
            "East Delhi",
            28.6279,
            77.2784
        ],
        "NEW DELHI": [
            "New Delhi",
            28.6139,
            77.209
        ],
        "NORTH DELHI": [
            "North Delhi",
            28.7041,
            77.1025
        ],
        "NORTH EAST DELHI": [
            "North East Delhi",
            28.6926,
            77.2732
        ],
        "NORTH WEST DELHI": [
            "North West Delhi",
            28.7297,
            77.1264
        ],
        "SHAHDARA": [
            "Shahdara",
            28.6738,
            77.2917
        ],
        "SOUTH DELHI": [
            "South Delhi",
            28.54,
            77.2
        ],
        "SOUTH EAST DELHI": [
            "South East Delhi",
            28.55,
            77.26
        ],
        "SOUTH WEST DELHI": [
            "South West Delhi",
            28.58,
            77.05
        ],
        "WEST DELHI": [
            "West Delhi",
            28.65,
            77.1
        ],
        "DELHI": [
            "New Delhi",
            28.6139,
            77.209
        ]
    },
    "Ladakh": {
        "LEH": [
            "Leh",
            34.1526,
            77.5771
        ],
        "KARGIL": [
            "Kargil",
            34.5539,
            76.1349
        ]
    },
    "Lakshadweep": {
        "LAKSHADWEEP": [
            "Kavaratti",
            10.5667,
            72.6417
        ],
        "KAVARATTI": [
            "Kavaratti",
            10.5667,
            72.6417
        ],
        "AGATTI": [
            "Agatti",
            10.8533,
            72.1931
        ],
        "ANDROTT": [
            "Andrott",
            10.8167,
            73.6667
        ],
        "MINICOY": [
            "Minicoy",
            8.2833,
            73.05
        ]
    },
    "Sikkim": {
        "EAST SIKKIM": [
            "Gangtok",
            27.3389,
            88.6065
        ],
        "NORTH SIKKIM": [
            "Mangan",
            27.505,
            88.528
        ],
        "SOUTH SIKKIM": [
            "Namchi",
            27.1667,
            88.35
        ],
        "WEST SIKKIM": [
            "Gyalshing",
            27.2833,
            88.25
        ],
        "GANGTOK": [
            "Gangtok",
            27.3389,
            88.6065
        ]
    }
}

def get_district_reference(
    district_raw: str,
    state: str | None = None
) -> dict[str, Any] | None:
    """Look up verified administrative district coordinates from reference data."""
    if not district_raw:
        return None
    
    norm_dist = normalize_label(district_raw)
    stripped_dist = strip_administrative_noise(district_raw)
    
    canonical_state = get_canonical_state(state) if state else None
    
    candidate_states = [canonical_state] if canonical_state else list(DISTRICT_COORDS.keys())
    
    for st in candidate_states:
        dist_map = DISTRICT_COORDS.get(st, {})
        # 1. Exact or normalized key match
        for d_key, (c_name, lat, lon) in dist_map.items():
            norm_key = normalize_label(d_key)
            norm_cname = normalize_label(c_name)
            if norm_dist in (norm_key, norm_cname) or stripped_dist in (norm_key, norm_cname):
                return {
                    "state": st,
                    "district": d_key,
                    "name": c_name,
                    "display_name": f"{c_name}, {st}, India",
                    "latitude": lat,
                    "longitude": lon,
                    "source": "reference_dataset"
                }
            if are_location_aliases(norm_dist, norm_key) or are_location_aliases(norm_dist, norm_cname):
                return {
                    "state": st,
                    "district": d_key,
                    "name": c_name,
                    "display_name": f"{c_name}, {st}, India",
                    "latitude": lat,
                    "longitude": lon,
                    "source": "reference_dataset"
                }
    return None

# ==============================================================================
# 7. PIN CODE RESOLUTION
# ==============================================================================

PIN_CODE_MAP: dict[str, dict[str, Any]] = {
    "583101": {
        "name": "Ballari Head Post Office",
        "district": "BALLARI",
        "state": "Karnataka",
        "latitude": 15.1394,
        "longitude": 76.9214
    },
    "583102": {
        "name": "Cowl Bazar, Ballari",
        "district": "BALLARI",
        "state": "Karnataka",
        "latitude": 15.15,
        "longitude": 76.91
    },
    "583103": {
        "name": "Cantonment, Ballari",
        "district": "BALLARI",
        "state": "Karnataka",
        "latitude": 15.16,
        "longitude": 76.93
    },
    "560001": {
        "name": "Bengaluru G.P.O.",
        "district": "BENGALURU URBAN",
        "state": "Karnataka",
        "latitude": 12.9784,
        "longitude": 77.5959
    },
    "560002": {
        "name": "Bangalore City",
        "district": "BENGALURU URBAN",
        "state": "Karnataka",
        "latitude": 12.965,
        "longitude": 77.58
    },
    "570001": {
        "name": "Mysuru Head Post Office",
        "district": "MYSURU",
        "state": "Karnataka",
        "latitude": 12.3052,
        "longitude": 76.6552
    },
    "585101": {
        "name": "Kalaburagi Head Post Office",
        "district": "KALABURAGI",
        "state": "Karnataka",
        "latitude": 17.3297,
        "longitude": 76.8343
    },
    "590001": {
        "name": "Belagavi Head Post Office",
        "district": "BELAGAVI",
        "state": "Karnataka",
        "latitude": 15.8497,
        "longitude": 74.4977
    },
    "122001": {
        "name": "Gurugram Head Post Office",
        "district": "GURUGRAM",
        "state": "Haryana",
        "latitude": 28.4595,
        "longitude": 77.0266
    },
    "211001": {
        "name": "Prayagraj Head Post Office",
        "district": "PRAYAGRAJ",
        "state": "Uttar Pradesh",
        "latitude": 25.4358,
        "longitude": 81.8463
    },
    "400001": {
        "name": "Mumbai G.P.O.",
        "district": "MUMBAI",
        "state": "Maharashtra",
        "latitude": 18.9402,
        "longitude": 72.8358
    },
    "700001": {
        "name": "Kolkata G.P.O.",
        "district": "KOLKATA",
        "state": "West Bengal",
        "latitude": 22.5726,
        "longitude": 88.35
    },
    "600001": {
        "name": "Chennai G.P.O.",
        "district": "CHENNAI",
        "state": "Tamil Nadu",
        "latitude": 13.0878,
        "longitude": 80.2885
    },
    "110001": {
        "name": "New Delhi G.P.O.",
        "district": "NEW DELHI",
        "state": "Delhi",
        "latitude": 28.627,
        "longitude": 77.2155
    },
    "500001": {
        "name": "Hyderabad G.P.O.",
        "district": "HYDERABAD",
        "state": "Telangana",
        "latitude": 17.385,
        "longitude": 78.4867
    },
    "411001": {
        "name": "Pune Head Post Office",
        "district": "PUNE",
        "state": "Maharashtra",
        "latitude": 18.5204,
        "longitude": 73.8567
    },
    "380001": {
        "name": "Ahmedabad G.P.O.",
        "district": "AHMEDABAD",
        "state": "Gujarat",
        "latitude": 23.0225,
        "longitude": 72.5714
    },
    "302001": {
        "name": "Jaipur G.P.O.",
        "district": "JAIPUR",
        "state": "Rajasthan",
        "latitude": 26.9124,
        "longitude": 75.7873
    },
    "226001": {
        "name": "Lucknow G.P.O.",
        "district": "LUCKNOW",
        "state": "Uttar Pradesh",
        "latitude": 26.8467,
        "longitude": 80.9462
    },
    "800001": {
        "name": "Patna G.P.O.",
        "district": "PATNA",
        "state": "Bihar",
        "latitude": 25.6,
        "longitude": 85.1333
    }
}
PIN_CIRCLE_MAP: dict[str, tuple[str, float, float]] = {
    "11": [
        "Delhi",
        28.6139,
        77.209
    ],
    "12": [
        "Haryana",
        28.4595,
        77.0266
    ],
    "13": [
        "Haryana",
        29.9695,
        76.8783
    ],
    "14": [
        "Punjab",
        30.901,
        75.8573
    ],
    "15": [
        "Punjab",
        30.211,
        74.9455
    ],
    "16": [
        "Chandigarh",
        30.7333,
        76.7794
    ],
    "17": [
        "Himachal Pradesh",
        31.1048,
        77.1734
    ],
    "18": [
        "Jammu and Kashmir",
        32.7266,
        74.857
    ],
    "19": [
        "Jammu and Kashmir",
        34.0837,
        74.7973
    ],
    "20": [
        "Uttar Pradesh",
        27.5706,
        80.0982
    ],
    "21": [
        "Uttar Pradesh",
        25.4358,
        81.8463
    ],
    "22": [
        "Uttar Pradesh",
        26.8467,
        80.9462
    ],
    "23": [
        "Uttar Pradesh",
        25.3176,
        82.9739
    ],
    "24": [
        "Uttarakhand",
        30.3165,
        78.0322
    ],
    "25": [
        "Uttar Pradesh",
        28.9845,
        77.7064
    ],
    "26": [
        "Uttarakhand",
        29.3803,
        79.4636
    ],
    "27": [
        "Uttar Pradesh",
        26.7606,
        83.3732
    ],
    "28": [
        "Uttar Pradesh",
        27.1767,
        78.0081
    ],
    "30": [
        "Rajasthan",
        26.9124,
        75.7873
    ],
    "31": [
        "Rajasthan",
        24.5854,
        73.7125
    ],
    "32": [
        "Rajasthan",
        25.18,
        75.83
    ],
    "33": [
        "Rajasthan",
        28.0229,
        73.3119
    ],
    "34": [
        "Rajasthan",
        26.2389,
        73.0243
    ],
    "36": [
        "Gujarat",
        22.3039,
        70.8022
    ],
    "37": [
        "Gujarat",
        23.242,
        69.6669
    ],
    "38": [
        "Gujarat",
        23.0225,
        72.5714
    ],
    "39": [
        "Gujarat",
        21.1702,
        72.8311
    ],
    "40": [
        "Maharashtra",
        18.9402,
        72.8358
    ],
    "41": [
        "Maharashtra",
        18.5204,
        73.8567
    ],
    "42": [
        "Maharashtra",
        19.9975,
        73.7898
    ],
    "43": [
        "Maharashtra",
        19.8762,
        75.3433
    ],
    "44": [
        "Maharashtra",
        21.1458,
        79.0882
    ],
    "45": [
        "Madhya Pradesh",
        22.7196,
        75.8577
    ],
    "46": [
        "Madhya Pradesh",
        23.2599,
        77.4126
    ],
    "47": [
        "Madhya Pradesh",
        26.2183,
        78.1828
    ],
    "48": [
        "Madhya Pradesh",
        23.1815,
        79.9864
    ],
    "49": [
        "Chhattisgarh",
        21.2514,
        81.6296
    ],
    "50": [
        "Telangana",
        17.385,
        78.4867
    ],
    "51": [
        "Andhra Pradesh",
        14.4673,
        78.8242
    ],
    "52": [
        "Andhra Pradesh",
        16.3067,
        80.4365
    ],
    "53": [
        "Andhra Pradesh",
        17.6868,
        83.2185
    ],
    "56": [
        "Karnataka",
        12.9716,
        77.5946
    ],
    "57": [
        "Karnataka",
        12.3052,
        76.6552
    ],
    "58": [
        "Karnataka",
        15.1394,
        76.9214
    ],
    "59": [
        "Karnataka",
        15.8497,
        74.4977
    ],
    "60": [
        "Tamil Nadu",
        13.0827,
        80.2707
    ],
    "61": [
        "Tamil Nadu",
        10.7905,
        79.1378
    ],
    "62": [
        "Tamil Nadu",
        9.9252,
        78.1198
    ],
    "63": [
        "Tamil Nadu",
        11.6643,
        78.146
    ],
    "64": [
        "Tamil Nadu",
        11.0168,
        76.9558
    ],
    "67": [
        "Kerala",
        11.2588,
        75.7804
    ],
    "68": [
        "Kerala",
        9.9312,
        76.2673
    ],
    "69": [
        "Kerala",
        8.5241,
        76.9366
    ],
    "70": [
        "West Bengal",
        22.5726,
        88.3639
    ],
    "71": [
        "West Bengal",
        23.2324,
        87.8615
    ],
    "72": [
        "West Bengal",
        22.4285,
        87.3238
    ],
    "73": [
        "West Bengal",
        26.7271,
        88.3953
    ],
    "74": [
        "West Bengal",
        22.9868,
        88.4345
    ],
    "75": [
        "Odisha",
        20.2961,
        85.8245
    ],
    "76": [
        "Odisha",
        19.315,
        84.7941
    ],
    "77": [
        "Odisha",
        21.4669,
        83.9812
    ],
    "78": [
        "Assam",
        26.1445,
        91.7362
    ],
    "79": [
        "North East",
        24.817,
        93.9368
    ],
    "80": [
        "Bihar",
        25.5941,
        85.1376
    ],
    "81": [
        "Bihar",
        25.2425,
        86.9842
    ],
    "82": [
        "Bihar",
        24.7914,
        85.0002
    ],
    "83": [
        "Jharkhand",
        23.3441,
        85.3096
    ],
    "84": [
        "Bihar",
        26.1209,
        85.3647
    ],
    "85": [
        "Bihar",
        25.7711,
        87.4753
    ]
}

def resolve_pin_code(pin_code: str) -> dict[str, Any] | None:
    """Resolve a 6-digit Indian Postal Index Number (PIN) to coordinates and administrative context."""
    digits = re.sub(r"\D", "", pin_code)
    if len(digits) != 6:
        return None
    
    if digits in PIN_CODE_MAP:
        info = PIN_CODE_MAP[digits]
        return {
            "name": info["name"],
            "district": info["district"],
            "state": info["state"],
            "display_name": f"{info['name']}, {info['state']} - {digits}, India",
            "latitude": info["latitude"],
            "longitude": info["longitude"],
            "source": "pin_code_map"
        }
    
    prefix = digits[:2]
    if prefix in PIN_CIRCLE_MAP:
        state, lat, lon = PIN_CIRCLE_MAP[prefix]
        return {
            "name": f"PIN {digits}",
            "district": None,
            "state": state,
            "display_name": f"PIN {digits}, {state}, India",
            "latitude": lat,
            "longitude": lon,
            "source": "pin_circle_map"
        }
        
    return None

# ==============================================================================
# 8. QUERY PARSING & DISPATCH
# ==============================================================================

def parse_location_query(query: str) -> dict[str, Any]:
    """Parse unstructured user query into structured components: (name, state, pin_code, coordinates)."""
    raw = query.strip()
    
    # 1. Coordinate check
    coord_match = re.match(r"^[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?),\s*[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)$", raw)
    if coord_match:
        parts = [float(p.strip()) for p in raw.split(",")]
        return {
            "type": "coordinates",
            "latitude": parts[0],
            "longitude": parts[1],
            "query": raw
        }
        
    # 2. Check for 6-digit PIN code
    pin_match = re.search(r"\b([1-9][0-9]{5})\b", raw)
    pin_code = pin_match.group(1) if pin_match else None
    
    # 3. Comma-separated or whitespace separation
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    
    detected_state: str | None = None
    place_candidate: str = parts[0] if parts else raw
    
    # Check if any segment is a recognized state
    for idx, part in enumerate(parts):
        st = get_canonical_state(part)
        if st:
            detected_state = st
            # Other parts constitute place candidate
            remaining = [parts[i] for i in range(len(parts)) if i != idx and parts[i].casefold() != "india"]
            if remaining:
                place_candidate = remaining[0]
            break
            
    # If no comma-delimited state found, check trailing words
    if not detected_state:
        words = raw.split()
        for i in range(len(words), 0, -1):
            subphrase = " ".join(words[i-1:])
            st = get_canonical_state(subphrase)
            if st:
                detected_state = st
                place_candidate = " ".join(words[:i-1]).strip().rstrip(",")
                break
                
    # Filter out "India" from place candidate
    place_candidate = re.sub(r"\b(india|bharat)\b", "", place_candidate, flags=re.IGNORECASE).strip().strip(",")
    
    return {
        "type": "pin_code" if (pin_code and not place_candidate) else "location",
        "pin_code": pin_code,
        "place_name": place_candidate or raw,
        "state": detected_state,
        "raw_query": raw
    }
