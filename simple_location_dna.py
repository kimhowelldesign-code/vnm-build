"""
VetNearMe Simplified Location DNA System
No complex APIs needed - works with your existing setup!
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
import json
import hashlib

app = FastAPI(title="VetNearMe Simple Location DNA")

# ============================================
# SIMPLIFIED DATA - No external APIs needed!
# ============================================

LOCATION_DATA = {
    # FLORIDA CITIES
    "FL": {
        "default": {
            "wildlife": ["alligators", "snakes", "wild boars", "panthers"],
            "venomous": ["coral snakes", "cottonmouths", "rattlesnakes"],
            "climate": "subtropical",
            "summer_temp": 90,
            "winter_temp": 65,
            "natural_hazards": ["hurricanes", "flooding", "heat waves"],
            "seasonal_risks": {
                "summer": ["heatstroke", "dehydration", "snake bites", "hurricane prep"],
                "fall": ["hurricane season", "toxic toads", "mosquito diseases"],
                "winter": ["tourist season crowds", "seasonal allergies"],
                "spring": ["flea explosion", "allergies", "snake activity"]
            },
            "common_emergencies": [
                "Heatstroke and dehydration",
                "Snake bites (venomous)",
                "Alligator encounters",
                "Toad toxicity (Bufo toads)",
                "Hurricane injuries"
            ]
        }
    },
    "TX": {
        "default": {
            "wildlife": ["coyotes", "rattlesnakes", "wild hogs", "scorpions"],
            "venomous": ["rattlesnakes", "copperheads", "coral snakes", "black widows"],
            "climate": "varied_hot",
            "summer_temp": 95,
            "winter_temp": 50,
            "natural_hazards": ["tornadoes", "flooding", "drought", "heat waves"],
            "seasonal_risks": {
                "summer": ["extreme heat", "dehydration", "snake activity", "fire ants"],
                "fall": ["football season crowds", "rattlesnake activity"],
                "winter": ["cedar fever allergies", "antifreeze poisoning"],
                "spring": ["tornado season", "flooding", "allergies", "snake breeding"]
            },
            "common_emergencies": [
                "Rattlesnake bites",
                "Heat exhaustion",
                "Fire ant attacks",
                "Scorpion stings",
                "Flash flood injuries"
            ]
        }
    },
    "CA": {
        "default": {
            "wildlife": ["coyotes", "mountain lions", "rattlesnakes", "black bears"],
            "venomous": ["rattlesnakes", "black widows", "brown recluse"],
            "climate": "mediterranean",
            "summer_temp": 85,
            "winter_temp": 55,
            "natural_hazards": ["earthquakes", "wildfires", "drought", "mudslides"],
            "seasonal_risks": {
                "summer": ["wildfire smoke", "foxtail injuries", "dehydration"],
                "fall": ["fire season peak", "mushroom poisoning"],
                "winter": ["mudslides", "rain toxins", "antifreeze"],
                "spring": ["rattlesnake emergence", "bee swarms", "allergies"]
            },
            "common_emergencies": [
                "Foxtail grass injuries",
                "Wildfire smoke inhalation",
                "Rattlesnake bites",
                "Earthquake injuries",
                "Toxic mushroom ingestion"
            ]
        }
    },
    "CO": {
        "default": {
            "wildlife": ["black bears", "mountain lions", "elk", "rattlesnakes"],
            "venomous": ["prairie rattlesnakes", "black widows"],
            "climate": "alpine",
            "summer_temp": 80,
            "winter_temp": 30,
            "natural_hazards": ["wildfires", "avalanches", "altitude", "blizzards"],
            "seasonal_risks": {
                "summer": ["altitude sickness", "wildlife encounters", "heat at altitude"],
                "fall": ["hunting season", "bear preparation", "early snow"],
                "winter": ["hypothermia", "ice melt toxicity", "avalanche zones"],
                "spring": ["bear awakening", "rattlesnake emergence", "snowmelt toxins"]
            },
            "common_emergencies": [
                "Altitude sickness",
                "Wildlife encounters (bears/lions)",
                "Hypothermia and frostbite",
                "Ice melt poisoning",
                "Marijuana toxicity"
            ]
        }
    },
    "PA": {
        "default": {
            "wildlife": ["deer", "black bears", "coyotes", "foxes"],
            "venomous": ["timber rattlesnakes", "copperheads"],
            "climate": "temperate",
            "summer_temp": 85,
            "winter_temp": 35,
            "natural_hazards": ["flooding", "winter storms", "tornadoes"],
            "seasonal_risks": {
                "summer": ["tick diseases", "heatstroke", "mushroom poisoning"],
                "fall": ["hunting season", "antifreeze", "mushrooms"],
                "winter": ["ice melt toxicity", "hypothermia", "antifreeze"],
                "spring": ["tick emergence", "flooding", "allergies"]
            },
            "common_emergencies": [
                "Tick-borne diseases (Lyme)",
                "Deer collision injuries",
                "Antifreeze poisoning",
                "Ice melt toxicity",
                "Seasonal allergies"
            ]
        }
    },
    "NY": {
        "default": {
            "wildlife": ["deer", "black bears", "coyotes", "raccoons"],
            "venomous": ["timber rattlesnakes", "copperheads"],
            "climate": "temperate",
            "summer_temp": 80,
            "winter_temp": 30,
            "natural_hazards": ["blizzards", "flooding", "hurricanes", "ice storms"],
            "seasonal_risks": {
                "summer": ["tick diseases", "heatstroke in city", "toxic algae"],
                "fall": ["rat poison increase", "antifreeze", "mushrooms"],
                "winter": ["salt toxicity", "hypothermia", "indoor heating dangers"],
                "spring": ["tick explosion", "flooding", "pesticides"]
            },
            "common_emergencies": [
                "Rat poison ingestion",
                "Salt and ice melt toxicity",
                "Tick-borne diseases",
                "Heat exhaustion (city)",
                "Toxic substance ingestion"
            ]
        }
    }
}

# City similarity mappings (which cities are similar to each other)
CITY_SIMILARITIES = {
    # Florida cities - all similar
    ("Miami", "FL"): ["Fort Lauderdale, FL", "West Palm Beach, FL", "Boca Raton, FL", "Hollywood, FL"],
    ("Orlando", "FL"): ["Tampa, FL", "Jacksonville, FL", "St. Petersburg, FL"],
    ("Fort Lauderdale", "FL"): ["Miami, FL", "Pompano Beach, FL", "Hollywood, FL"],

    # Texas cities
    ("Houston", "TX"): ["San Antonio, TX", "Dallas, TX", "Austin, TX"],
    ("Austin", "TX"): ["San Antonio, TX", "Dallas, TX", "Houston, TX"],

    # California cities
    ("Los Angeles", "CA"): ["San Diego, CA", "Long Beach, CA", "Anaheim, CA"],
    ("San Francisco", "CA"): ["Oakland, CA", "San Jose, CA", "Berkeley, CA"],

    # Mountain cities
    ("Denver", "CO"): ["Colorado Springs, CO", "Boulder, CO", "Salt Lake City, UT"],

    # Northeast cities
    ("Philadelphia", "PA"): ["Pittsburgh, PA", "Newark, NJ", "Baltimore, MD"],
    ("New York", "NY"): ["Newark, NJ", "Jersey City, NJ", "Yonkers, NY"]
}

class LocationRequest(BaseModel):
    city: str
    state: str
    lat: float
    lng: float

class SimplifiedCityDNA(BaseModel):
    city: str
    state: str
    lat: float
    lng: float

    # Essential location data
    climate_type: str
    avg_summer_temp: int
    avg_winter_temp: int

    # Wildlife & hazards
    common_wildlife: List[str]
    venomous_species: List[str]
    natural_hazards: List[str]

    # Content generation data
    seasonal_risks: Dict[str, List[str]]
    common_emergencies: List[str]
    priority_keywords: List[str]

    # Similarity data
    similar_cities: List[str]
    content_reuse_score: float

@app.post("/simple/location-dna")
async def create_simple_dna(request: LocationRequest):
    """Generate simplified city DNA without external APIs"""

    # Get state-level defaults
    state_data = LOCATION_DATA.get(request.state, LOCATION_DATA.get("FL"))["default"]

    # Create city DNA
    city_dna = SimplifiedCityDNA(
        city=request.city,
        state=request.state,
        lat=request.lat,
        lng=request.lng,
        climate_type=state_data["climate"],
        avg_summer_temp=state_data["summer_temp"],
        avg_winter_temp=state_data["winter_temp"],
        common_wildlife=state_data["wildlife"],
        venomous_species=state_data["venomous"],
        natural_hazards=state_data["natural_hazards"],
        seasonal_risks=state_data["seasonal_risks"],
        common_emergencies=state_data["common_emergencies"],
        priority_keywords=generate_keywords(request.city, request.state, state_data),
        similar_cities=find_similar_cities(request.city, request.state),
        content_reuse_score=calculate_reuse_score(request.city, request.state)
    )

    return city_dna

def generate_keywords(city: str, state: str, state_data: Dict) -> List[str]:
    """Generate SEO keywords based on location data"""
    keywords = []

    # Wildlife-based keywords
    for animal in state_data["wildlife"][:3]:
        keywords.append(f"dog {animal} encounter {city}")
        keywords.append(f"{animal} pet safety")

    # Emergency keywords
    for emergency in state_data["common_emergencies"][:3]:
        base = emergency.lower().replace(" and ", " ").replace(" ", "-")
        keywords.append(f"{base} {city}")

    # Seasonal keywords
    current_month = datetime.now().month
    if 6 <= current_month <= 8:
        season = "summer"
    elif 9 <= current_month <= 11:
        season = "fall"
    elif current_month in [12, 1, 2]:
        season = "winter"
    else:
        season = "spring"

    for risk in state_data["seasonal_risks"][season][:2]:
        keywords.append(f"{risk} dogs {city}")

    return keywords

def find_similar_cities(city: str, state: str) -> List[str]:
    """Find similar cities for content reuse"""
    city_key = (city, state)

    # Check if we have similarity data for this city
    if city_key in CITY_SIMILARITIES:
        return CITY_SIMILARITIES[city_key]

    # Otherwise return other cities in same state
    similar = []
    for key, cities in CITY_SIMILARITIES.items():
        if key[1] == state and key[0] != city:
            similar.append(f"{key[0]}, {key[1]}")
            if len(similar) >= 3:
                break

    return similar

def calculate_reuse_score(city: str, state: str) -> float:
    """Calculate how much content can be reused"""
    city_key = (city, state)

    # High reuse for known similar cities
    if city_key in CITY_SIMILARITIES:
        return 0.85

    # Medium reuse for same state
    for key in CITY_SIMILARITIES.keys():
        if key[1] == state:
            return 0.65

    # Lower reuse for unknown cities
    return 0.35

@app.get("/simple/content-template/{city}/{state}")
async def get_content_template(city: str, state: str):
    """Get content template for a city"""

    state_data = LOCATION_DATA.get(state, LOCATION_DATA.get("FL"))["default"]

    # Build content sections
    sections = {
        "emergency_topics": state_data["common_emergencies"],
        "seasonal_content": state_data["seasonal_risks"],
        "local_hazards": state_data["wildlife"] + state_data["venomous"],
        "natural_disasters": state_data["natural_hazards"]
    }

    # Generate article titles
    article_titles = []

    # Emergency articles
    for emergency in state_data["common_emergencies"][:5]:
        article_titles.append(f"{emergency} in {city} - Emergency Pet Guide")

    # Seasonal articles
    current_month = datetime.now().month
    season = "summer" if 6 <= current_month <= 8 else "winter"
    for risk in state_data["seasonal_risks"][season][:3]:
        article_titles.append(f"{risk} - Protecting Your Pet in {city}")

    # Wildlife articles
    for animal in state_data["wildlife"][:2]:
        article_titles.append(f"What To Do If Your Dog Encounters {animal.title()} in {city}")

    # Prevention articles
    article_titles.extend([
        f"Year-Round Pet Safety Tips for {city} Residents",
        f"Finding Emergency Vets in {city}, {state}",
        f"Pet First Aid Kit Essentials for {city} Pet Owners"
    ])

    return {
        "city": city,
        "state": state,
        "sections": sections,
        "article_titles": article_titles[:13],  # Return 13 articles as per your workflow
        "content_strategy": "localized" if calculate_reuse_score(city, state) > 0.6 else "original",
        "reuse_potential": calculate_reuse_score(city, state)
    }

@app.post("/simple/batch-process")
async def process_multiple_cities(cities: List[LocationRequest]):
    """Process multiple cities at once"""
    results = []

    for city_request in cities:
        dna = await create_simple_dna(city_request)
        template = await get_content_template(city_request.city, city_request.state)

        results.append({
            "city": city_request.city,
            "state": city_request.state,
            "dna": dna,
            "template": template,
            "savings_estimate": "$52" if dna.content_reuse_score > 0.8 else "$26" if dna.content_reuse_score > 0.6 else "$0"
        })

    return {
        "processed": len(results),
        "total_savings": sum([52 if r["dna"].content_reuse_score > 0.8 else 26 if r["dna"].content_reuse_score > 0.6 else 0 for r in results]),
        "results": results
    }

# Simple health check
@app.get("/")
async def health_check():
    return {"status": "running", "service": "VetNearMe Simple Location DNA"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
