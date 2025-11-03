"""
Location Profiler
Analyzes geographic locations to determine climate zones, hazards, and characteristics
Used for intelligent content matching and localization
"""
from typing import Dict, List, Any
from datetime import datetime
from database.models import SessionLocal, LocationProfile


class LocationProfiler:
    """
    Analyzes locations to create comprehensive profiles for content matching
    """

    # Climate zone mappings by state
    CLIMATE_ZONES = {
        'FL': 'humid subtropical',
        'GA': 'humid subtropical',
        'AL': 'humid subtropical',
        'LA': 'humid subtropical',
        'TX': 'humid subtropical',
        'SC': 'humid subtropical',
        'NC': 'humid subtropical',
        'AZ': 'hot desert',
        'NV': 'hot desert',
        'NM': 'hot desert',
        'CA': 'mediterranean',
        'OR': 'oceanic',
        'WA': 'oceanic',
        'ID': 'continental',
        'MT': 'continental',
        'WY': 'continental',
        'CO': 'continental',
        'UT': 'continental',
        'ND': 'continental',
        'SD': 'continental',
        'NE': 'continental',
        'KS': 'continental',
        'OK': 'continental',
        'MN': 'continental',
        'WI': 'continental',
        'MI': 'continental',
        'IL': 'continental',
        'IN': 'continental',
        'OH': 'continental',
        'IA': 'continental',
        'MO': 'continental',
        'AR': 'humid subtropical',
        'MS': 'humid subtropical',
        'TN': 'humid subtropical',
        'KY': 'humid subtropical',
        'VA': 'humid subtropical',
        'WV': 'humid subtropical',
        'MD': 'humid subtropical',
        'DE': 'humid subtropical',
        'PA': 'humid continental',
        'NJ': 'humid continental',
        'NY': 'humid continental',
        'CT': 'humid continental',
        'RI': 'humid continental',
        'MA': 'humid continental',
        'VT': 'humid continental',
        'NH': 'humid continental',
        'ME': 'humid continental',
    }

    # Geographic features by region
    COASTAL_STATES = ['FL', 'CA', 'WA', 'OR', 'TX', 'LA', 'MS', 'AL', 'GA', 'SC', 'NC', 'VA', 'MD', 'DE', 'NJ', 'NY', 'CT', 'RI', 'MA', 'NH', 'ME']
    MOUNTAINOUS_STATES = ['CO', 'UT', 'WY', 'MT', 'ID', 'NV', 'CA', 'OR', 'WA', 'AZ', 'NM']

    # Seasonal hazards by region
    HAZARDS = {
        'humid subtropical': {
            'seasonal': ['hurricanes', 'extreme heat', 'flooding', 'tornadoes'],
            'year_round': ['high humidity', 'mosquitoes', 'ticks', 'venomous snakes', 'fire ants']
        },
        'hot desert': {
            'seasonal': ['extreme heat', 'monsoons', 'flash floods'],
            'year_round': ['heat exhaustion', 'rattlesnakes', 'scorpions', 'low humidity']
        },
        'mediterranean': {
            'seasonal': ['wildfires', 'earthquakes', 'drought'],
            'year_round': ['rattlesnakes', 'poison oak', 'coyotes']
        },
        'oceanic': {
            'seasonal': ['heavy rain', 'flooding'],
            'year_round': ['cool temperatures', 'dampness', 'slug bait poisoning']
        },
        'continental': {
            'seasonal': ['extreme cold', 'blizzards', 'ice storms', 'tornadoes'],
            'year_round': ['temperature extremes', 'ticks', 'wildlife encounters']
        },
        'humid continental': {
            'seasonal': ['snow storms', 'ice', 'extreme cold', 'summer heat'],
            'year_round': ['ticks', 'lyme disease', 'temperature swings']
        }
    }

    # Temperature patterns by climate zone
    TEMPERATURE_PATTERNS = {
        'humid subtropical': {
            'summer_high': 90,
            'summer_low': 75,
            'winter_high': 65,
            'winter_low': 45,
            'humidity': 'high'
        },
        'hot desert': {
            'summer_high': 110,
            'summer_low': 80,
            'winter_high': 70,
            'winter_low': 45,
            'humidity': 'very low'
        },
        'mediterranean': {
            'summer_high': 85,
            'summer_low': 60,
            'winter_high': 65,
            'winter_low': 45,
            'humidity': 'low to moderate'
        },
        'oceanic': {
            'summer_high': 75,
            'summer_low': 55,
            'winter_high': 50,
            'winter_low': 40,
            'humidity': 'high'
        },
        'continental': {
            'summer_high': 85,
            'summer_low': 60,
            'winter_high': 30,
            'winter_low': 10,
            'humidity': 'moderate'
        },
        'humid continental': {
            'summer_high': 80,
            'summer_low': 65,
            'winter_high': 35,
            'winter_low': 20,
            'humidity': 'moderate to high'
        }
    }

    def __init__(self):
        """Initialize the location profiler"""
        pass

    def create_profile(self, city: str, state: str, lat: float, lng: float) -> Dict[str, Any]:
        """
        Create a comprehensive location profile

        Args:
            city: City name
            state: Two-letter state code
            lat: Latitude
            lng: Longitude

        Returns:
            Dictionary containing location profile
        """

        # Get climate zone
        climate_zone = self.CLIMATE_ZONES.get(state, 'temperate')

        # Determine geographic features
        geographic_features = self._get_geographic_features(state, lat, lng)

        # Get hazards
        hazards = self.HAZARDS.get(climate_zone, {
            'seasonal': [],
            'year_round': []
        })

        # Get temperature patterns
        climate_details = self.TEMPERATURE_PATTERNS.get(climate_zone, {})

        # Store in database
        profile_data = {
            'city': city,
            'state': state,
            'climate_zone': climate_zone,
            'climate_details': climate_details,
            'geographic_features': geographic_features,
            'seasonal_hazards': hazards['seasonal'],
            'year_round_hazards': hazards['year_round'],
            'created_at': datetime.utcnow().isoformat()
        }

        # Save to database
        self._save_to_database(city, state, lat, lng, profile_data)

        return profile_data

    def _get_geographic_features(self, state: str, lat: float, lng: float) -> List[str]:
        """
        Determine geographic features based on location

        Args:
            state: State code
            lat: Latitude
            lng: Longitude

        Returns:
            List of geographic features
        """
        features = []

        # Check if coastal
        if state in self.COASTAL_STATES:
            features.append('coastal')

        # Check if mountainous
        if state in self.MOUNTAINOUS_STATES:
            features.append('mountainous')

        # Determine urban/rural based on coordinates (simplified)
        # Major cities have coordinates near known city centers
        major_cities = {
            'Tampa': (27.95, -82.46),
            'Orlando': (28.54, -81.38),
            'Miami': (25.76, -80.19),
            'Boise': (43.62, -116.20),
            'Phoenix': (33.45, -112.07),
            'Los Angeles': (34.05, -118.24),
            'San Francisco': (37.77, -122.42),
            'Seattle': (47.61, -122.33),
            'Denver': (39.74, -104.99),
            'Madison': (43.07, -89.38),
        }

        # Check if near major city (within ~0.5 degrees)
        is_urban = any(
            abs(lat - city_lat) < 0.5 and abs(lng - city_lng) < 0.5
            for city_lat, city_lng in major_cities.values()
        )

        if is_urban:
            features.append('urban')
        else:
            features.append('suburban')

        return features

    def _save_to_database(self, city: str, state: str, lat: float, lng: float, profile_data: Dict) -> None:
        """
        Save location profile to database

        Args:
            city: City name
            state: State code
            lat: Latitude
            lng: Longitude
            profile_data: Profile data to save
        """
        db = SessionLocal()
        try:
            # Check if profile already exists
            existing = db.query(LocationProfile).filter_by(
                city=city,
                state=state
            ).first()

            if existing:
                # Update existing profile
                existing.climate_zone = profile_data['climate_zone']
                existing.climate_details = profile_data['climate_details']
                existing.geographic_features = profile_data['geographic_features']
                existing.seasonal_hazards = profile_data['seasonal_hazards']
                existing.year_round_hazards = profile_data['year_round_hazards']
                existing.updated_at = datetime.utcnow()
            else:
                # Create new profile
                profile = LocationProfile(
                    city=city,
                    state=state,
                    lat=lat,
                    lng=lng,
                    climate_zone=profile_data['climate_zone'],
                    climate_details=profile_data['climate_details'],
                    geographic_features=profile_data['geographic_features'],
                    seasonal_hazards=profile_data['seasonal_hazards'],
                    year_round_hazards=profile_data['year_round_hazards']
                )
                db.add(profile)

            db.commit()
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def get_profile(self, city: str, state: str) -> Dict[str, Any]:
        """
        Retrieve existing location profile from database

        Args:
            city: City name
            state: State code

        Returns:
            Location profile dictionary or None
        """
        db = SessionLocal()
        try:
            profile = db.query(LocationProfile).filter_by(
                city=city,
                state=state
            ).first()

            if profile:
                return {
                    'city': profile.city,
                    'state': profile.state,
                    'climate_zone': profile.climate_zone,
                    'climate_details': profile.climate_details,
                    'geographic_features': profile.geographic_features,
                    'seasonal_hazards': profile.seasonal_hazards,
                    'year_round_hazards': profile.year_round_hazards,
                    'created_at': profile.created_at.isoformat()
                }
            return None
        finally:
            db.close()
