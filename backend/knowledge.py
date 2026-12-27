"""
Offline disease knowledge base: maps a predicted class name (PlantVillage style,
e.g. 'Tomato___Early_blight') to plain-language advice. Matching is by keyword
so it works for any subset of PlantVillage classes you train on.

This advice is general guidance only. Farmers should confirm with the local
Krishi Vigyan Kendra (KVK) / Raitha Samparka Kendra before spraying chemicals.
"""

HEALTHY = {
    "title": "Healthy leaf",
    "severity": "none",
    "summary": "No visible disease symptoms were detected on this leaf.",
    "treatment": [
        "No treatment needed.",
        "Keep monitoring the field every 5-7 days, especially after rain.",
    ],
    "prevention": [
        "Use clean seed and disease-free seedlings.",
        "Avoid over-watering and keep good air flow between plants.",
        "Rotate crops each season.",
    ],
}

# keyword (lower-case, spaces) -> advice
DISEASES = {
    "early blight": {
        "title": "Early blight",
        "severity": "medium",
        "summary": "Fungal disease causing brown spots with ring-like patterns, usually on older leaves first.",
        "treatment": [
            "Remove and destroy badly affected lower leaves.",
            "Spray a copper-based or other recommended fungicide as per local KVK advice.",
            "Avoid wetting leaves when irrigating; water at the base in the morning.",
        ],
        "prevention": ["Rotate with non-host crops for 2-3 years.", "Mulch to stop soil splash.", "Stake plants for air flow."],
    },
    "late blight": {
        "title": "Late blight",
        "severity": "high",
        "summary": "Fast-spreading disease causing dark, water-soaked patches; can destroy a field in days in cool wet weather.",
        "treatment": [
            "Act immediately: remove and bag infected plants; do not compost them.",
            "Apply a recommended fungicide quickly and repeat as per label and KVK guidance.",
            "Inform nearby farmers - spores travel by wind.",
        ],
        "prevention": ["Use resistant varieties where available.", "Avoid dense planting.", "Do not irrigate in the evening."],
    },
    "leaf mold": {
        "title": "Leaf mold",
        "severity": "medium",
        "summary": "Fungus that likes humid conditions; yellow patches on top, grey-olive mold underneath the leaf.",
        "treatment": ["Improve ventilation and reduce humidity.", "Remove infected leaves.", "Use a recommended fungicide if spreading."],
        "prevention": ["Space plants well.", "Avoid overhead watering."],
    },
    "septoria": {
        "title": "Septoria leaf spot",
        "severity": "medium",
        "summary": "Many small round spots with dark borders and light centres, starting on lower leaves.",
        "treatment": ["Remove affected leaves.", "Apply a recommended fungicide.", "Keep foliage dry."],
        "prevention": ["Rotate crops.", "Clear plant debris after harvest."],
    },
    "bacterial spot": {
        "title": "Bacterial spot",
        "severity": "medium",
        "summary": "Small dark, greasy-looking spots on leaves and fruit, spread by water splash.",
        "treatment": ["Remove infected plants parts.", "Copper-based spray can slow spread (follow local advice).", "Avoid working in wet fields."],
        "prevention": ["Use certified disease-free seed.", "Disinfect tools.", "Avoid overhead irrigation."],
    },
    "target spot": {
        "title": "Target spot",
        "severity": "medium",
        "summary": "Brown spots with concentric rings (like a target) on leaves and fruit.",
        "treatment": ["Remove infected leaves.", "Use a recommended fungicide.", "Improve air circulation."],
        "prevention": ["Rotate crops.", "Avoid dense canopy."],
    },
    "leaf curl": {
        "title": "Yellow leaf curl virus",
        "severity": "high",
        "summary": "Virus spread by whiteflies. Leaves curl upward and turn yellow; plants stay small.",
        "treatment": ["Remove and destroy infected plants (no cure for virus).", "Control whiteflies (yellow sticky traps, neem oil, recommended insecticide).", "Use insect-proof nets for nurseries."],
        "prevention": ["Plant resistant varieties.", "Control weeds that host whiteflies."],
    },
    "mosaic": {
        "title": "Mosaic virus",
        "severity": "high",
        "summary": "Mottled light and dark green patterns; leaves may be distorted.",
        "treatment": ["Remove and destroy infected plants (no cure for virus).", "Wash hands and disinfect tools.", "Control aphids and other insects."],
        "prevention": ["Use virus-free seed.", "Control weeds around the field."],
    },
    "spider mite": {
        "title": "Spider mites",
        "severity": "medium",
        "summary": "Tiny pests that cause yellow speckles and fine webbing on leaf undersides, worse in hot dry weather.",
        "treatment": ["Spray leaf undersides with water or neem oil.", "Use a recommended miticide if heavy.", "Encourage natural predators."],
        "prevention": ["Avoid water stress.", "Check under leaves weekly in dry season."],
    },
    "powdery mildew": {
        "title": "Powdery mildew",
        "severity": "medium",
        "summary": "White powdery coating on leaves.",
        "treatment": ["Remove badly affected leaves.", "Spray sulphur-based or recommended fungicide.", "Improve air flow."],
        "prevention": ["Avoid crowding plants.", "Choose resistant varieties."],
    },
    "rust": {
        "title": "Rust",
        "severity": "medium",
        "summary": "Orange-brown pustules on the leaf surface.",
        "treatment": ["Remove infected leaves.", "Apply a recommended fungicide early.", "Avoid overhead irrigation."],
        "prevention": ["Plant resistant varieties.", "Remove crop residue."],
    },
    "scab": {
        "title": "Scab",
        "severity": "medium",
        "summary": "Rough, olive-brown scabby spots on leaves and fruit.",
        "treatment": ["Remove fallen leaves.", "Use a recommended fungicide at early stage."],
        "prevention": ["Clean up debris.", "Prune for air flow."],
    },
    "black rot": {
        "title": "Black rot",
        "severity": "high",
        "summary": "Brown circular leaf spots that can spread to fruit, turning it black and hard.",
        "treatment": ["Remove infected leaves and fruit.", "Apply a recommended fungicide.", "Keep canopy open."],
        "prevention": ["Sanitation: remove mummified fruit.", "Prune for air flow."],
    },
    "leaf scorch": {
        "title": "Leaf scorch",
        "severity": "low",
        "summary": "Brown dry edges and patches, often due to fungus or water/heat stress.",
        "treatment": ["Water regularly during dry spells.", "Remove badly affected leaves."],
        "prevention": ["Mulch to hold moisture."],
    },
    "gray leaf spot": {
        "title": "Gray leaf spot",
        "severity": "medium",
        "summary": "Rectangular grey-tan lesions that follow the leaf veins.",
        "treatment": ["Use a recommended fungicide if spreading.", "Rotate crops and till residue."],
        "prevention": ["Plant resistant hybrids."],
    },
    "northern leaf blight": {
        "title": "Northern leaf blight",
        "severity": "medium",
        "summary": "Long grey-green cigar-shaped lesions on maize leaves.",
        "treatment": ["Apply a recommended fungicide if lesions reach upper leaves.", "Remove residue after harvest."],
        "prevention": ["Resistant hybrids", "Rotate crops."],
    },
    "citrus greening": {
        "title": "Citrus greening (HLB)",
        "severity": "high",
        "summary": "Bacterial disease spread by psyllids; blotchy yellow leaves and misshapen fruit.",
        "treatment": ["Remove and destroy infected trees; report to the horticulture department.", "Control psyllids."],
        "prevention": ["Plant disease-free saplings."],
    },
    "haunglongbing": {
        "title": "Citrus greening (HLB)",
        "severity": "high",
        "summary": "Bacterial disease spread by psyllids; blotchy yellow leaves and misshapen fruit.",
        "treatment": ["Remove and destroy infected trees; report to the horticulture department.", "Control psyllids."],
        "prevention": ["Plant disease-free saplings."],
    },
}

GENERIC = {
    "title": "Possible disease",
    "severity": "medium",
    "summary": "The model detected a possible problem. Please confirm with an expert.",
    "treatment": ["Isolate affected plants if possible.", "Take a clear photo and show it to your local agriculture officer / KVK."],
    "prevention": ["Keep fields clean and avoid over-watering."],
}


def normalize(label: str):
    """'Tomato___Early_blight' -> ('Tomato', 'early blight')"""
    parts = label.split("___", 1) if "___" in label else label.split("_", 1)
    if len(parts) == 1:
        parts = [parts[0], parts[0]]
    crop = parts[0].replace("_", " ").replace(",", "").strip()
    cond = parts[1].replace("_", " ").strip().lower()
    return crop, cond


def advice_for(label: str) -> dict:
    crop, cond = normalize(label)
    if "healthy" in cond:
        info = dict(HEALTHY)
    else:
        info = None
        for key, val in DISEASES.items():
            if key in cond:
                info = dict(val)
                break
        if info is None:
            info = dict(GENERIC)
            info["title"] = cond.title() if cond else GENERIC["title"]
    info["crop"] = crop
    info["condition"] = cond
    info["is_healthy"] = "healthy" in cond
    return info
