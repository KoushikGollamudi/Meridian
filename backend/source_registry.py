# MERIDIAN Source Registry

SOURCES = {

    "hackathons": [
        "Devpost",
        "MLH",
        "Lablab.ai",
        "HackerEarth",
        "Unstop"
    ],

    "ai_competitions": [
        "Kaggle",
        "AIcrowd",
        "DrivenData",
        "Zindi"
    ],

    "research": [
        "MIT PRIMES",
        "MIT THINK",
        "RSI"
    ],

    "organizations": [
        "Intel",
        "Google",
        "Microsoft",
        "NVIDIA",
        "NASA",
        "UNICEF",
        "United Nations",
        "World Bank"
    ]
}


def get_all_sources():

    all_sources = []

    for category in SOURCES.values():
        all_sources.extend(category)

    return all_sources