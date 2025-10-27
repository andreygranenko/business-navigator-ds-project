"""
Main script to collect cafe data from Google Places API for Riga.
Collects maximum properties and saves to both CSV and SQLite database.
"""

import os
import time
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import googlemaps
from tqdm import tqdm
import sqlite3
from sqlalchemy import create_engine

# Load environment variables
load_dotenv()


class RigaCafeCollector:
    """Collector for cafe data in Riga using Google Places API."""
    
    def __init__(self):
        """Initialize the collector with API credentials."""
        self.api_key = os.getenv('GOOGLE_PLACES_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_PLACES_API_KEY not found in environment variables")
        
        self.gmaps = googlemaps.Client(key=self.api_key)
        
        # Riga coordinates
        self.riga_center = {
            'lat': float(os.getenv('RIGA_CENTER_LAT', 56.9496)),
            'lng': float(os.getenv('RIGA_CENTER_LNG', 24.1052))
        }
        self.search_radius = int(os.getenv('SEARCH_RADIUS', 50000))
        
        # Storage for collected data
        self.all_cafes = []
        self.collected_place_ids = set()
        
    def search_cafes_nearby(self, location: Dict[str, float], radius: int = 5000) -> List[Dict]:
        """
        Search for cafes near a given location.
        
        Args:
            location: Dictionary with 'lat' and 'lng' keys
            radius: Search radius in meters (max 50000)
            
        Returns:
            List of cafe dictionaries with basic info
        """
        cafes = []
        
        try:
            # Search for cafes
            places_result = self.gmaps.places_nearby(
                location=(location['lat'], location['lng']),
                radius=radius,
                type='cafe'
            )
            
            cafes.extend(places_result.get('results', []))
            
            # Handle pagination - Google Places API returns max 60 results (20 per page)
            while 'next_page_token' in places_result:
                time.sleep(2)  # Required delay before next page request
                places_result = self.gmaps.places_nearby(
                    page_token=places_result['next_page_token']
                )
                cafes.extend(places_result.get('results', []))
                
        except Exception as e:
            print(f"Error searching cafes near {location}: {e}")
            
        return cafes
    
    def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific place.
        
        Args:
            place_id: Google Places ID
            
        Returns:
            Dictionary with detailed place information
        """
        try:
            # Request all available fields for maximum data
            place_details = self.gmaps.place(
                place_id=place_id,
                fields=[
                    'place_id', 'name', 'formatted_address', 'geometry',
                    'rating', 'user_ratings_total', 'price_level',
                    'opening_hours', 'website', 'formatted_phone_number',
                    'international_phone_number', 'type', 'reviews',
                    'photo', 'url', 'vicinity', 'business_status',
                    'plus_code', 'wheelchair_accessible_entrance',
                    'editorial_summary', 'address_component', 'icon',
                    'utc_offset', 'adr_address', 'current_opening_hours'
                ]
            )
            
            time.sleep(0.1)  # Small delay to avoid rate limiting
            return place_details.get('result')
            
        except Exception as e:
            print(f"Error getting details for place {place_id}: {e}")
            return None
    
    def extract_cafe_data(self, place_basic: Dict, place_details: Optional[Dict]) -> Dict[str, Any]:
        """
        Extract and structure all available data from a place.
        
        Args:
            place_basic: Basic place info from nearby search
            place_details: Detailed place info from place details API
            
        Returns:
            Dictionary with structured cafe data
        """
        # Combine basic and detailed info
        data = place_basic.copy()
        if place_details:
            data.update(place_details)
        
        # Extract structured data
        cafe_data = {
            # Basic identification
            'place_id': data.get('place_id'),
            'name': data.get('name'),
            'business_status': data.get('business_status'),
            
            # Location data
            'formatted_address': data.get('formatted_address'),
            'vicinity': data.get('vicinity'),
            'latitude': data.get('geometry', {}).get('location', {}).get('lat'),
            'longitude': data.get('geometry', {}).get('location', {}).get('lng'),
            'plus_code_global': data.get('plus_code', {}).get('global_code') if data.get('plus_code') else None,
            'plus_code_compound': data.get('plus_code', {}).get('compound_code') if data.get('plus_code') else None,
            
            # Rating and popularity
            'rating': data.get('rating'),
            'user_ratings_total': data.get('user_ratings_total'),
            'price_level': data.get('price_level'),
            
            # Contact information
            'website': data.get('website'),
            'formatted_phone_number': data.get('formatted_phone_number'),
            'international_phone_number': data.get('international_phone_number'),
            'google_maps_url': data.get('url'),
            
            # Business details
            'types': ','.join(data.get('types', [])) if data.get('types') else ','.join(data.get('type', [])) if data.get('type') else None,
            'wheelchair_accessible': data.get('wheelchair_accessible_entrance'),
            'editorial_summary': data.get('editorial_summary', {}).get('overview') if data.get('editorial_summary') else None,
            'icon_url': data.get('icon'),
            'utc_offset': data.get('utc_offset'),
            
            # Opening hours
            'opening_hours_available': data.get('opening_hours', {}).get('open_now') if data.get('opening_hours') else None,
            'opening_hours_weekday_text': json.dumps(data.get('opening_hours', {}).get('weekday_text', [])),
            'opening_hours_periods': json.dumps(data.get('opening_hours', {}).get('periods', [])),
            
            # Photos
            'photo_count': len(data.get('photos', [])),
            'photo_references': json.dumps([p.get('photo_reference') for p in data.get('photos', [])][:5]),  # First 5 photos
            
            # Reviews (summary statistics)
            'review_count': len(data.get('reviews', [])),
        }
        
        # Extract review statistics if available
        if data.get('reviews'):
            reviews = data.get('reviews', [])
            cafe_data['avg_review_rating'] = sum(r.get('rating', 0) for r in reviews) / len(reviews) if reviews else None
            cafe_data['latest_review_time'] = max([r.get('time', 0) for r in reviews]) if reviews else None
            cafe_data['latest_review_text'] = reviews[0].get('text', '') if reviews else None
            
            # Review text samples (first 3 reviews)
            cafe_data['review_texts'] = json.dumps([r.get('text', '')[:200] for r in reviews[:3]])
        else:
            cafe_data['avg_review_rating'] = None
            cafe_data['latest_review_time'] = None
            cafe_data['latest_review_text'] = None
            cafe_data['review_texts'] = json.dumps([])
        
        # Add collection timestamp
        cafe_data['collected_at'] = datetime.now().isoformat()
        
        return cafe_data
    
    def collect_all_cafes(self):
        """
        Main collection method using grid search to cover all of Riga.
        """
        print("🚀 Starting cafe collection for Riga...")
        print(f"📍 Center: ({self.riga_center['lat']}, {self.riga_center['lng']})")
        print(f"📏 Radius: {self.search_radius}m")
        
        # Create a grid of search points to cover Riga comprehensively
        # Each search point has a radius of 5km (overlapping to ensure full coverage)
        grid_points = self._generate_search_grid()
        
        print(f"🔍 Generated {len(grid_points)} search grid points")
        
        # Collect cafes from each grid point
        all_basic_cafes = []
        for point in tqdm(grid_points, desc="Searching grid points"):
            cafes = self.search_cafes_nearby(point, radius=5000)
            all_basic_cafes.extend(cafes)
            time.sleep(0.5)  # Rate limiting
        
        print(f"📦 Found {len(all_basic_cafes)} cafe results (with duplicates)")
        
        # Remove duplicates by place_id
        unique_cafes = {}
        for cafe in all_basic_cafes:
            place_id = cafe.get('place_id')
            if place_id and place_id not in unique_cafes:
                unique_cafes[place_id] = cafe
        
        print(f"✨ {len(unique_cafes)} unique cafes identified")
        
        # Get detailed information for each cafe
        print("📊 Collecting detailed information...")
        for place_id, basic_info in tqdm(unique_cafes.items(), desc="Getting details"):
            if place_id in self.collected_place_ids:
                continue
                
            details = self.get_place_details(place_id)
            cafe_data = self.extract_cafe_data(basic_info, details)
            self.all_cafes.append(cafe_data)
            self.collected_place_ids.add(place_id)
            
        print(f"✅ Collection complete! Total cafes: {len(self.all_cafes)}")
        
    def _generate_search_grid(self) -> List[Dict[str, float]]:
        """
        Generate a grid of search points to cover Riga comprehensively.
        
        Returns:
            List of coordinate dictionaries
        """
        # Approximate conversion: 1 degree latitude ≈ 111km
        # 1 degree longitude at Riga's latitude (56.95°) ≈ 62km
        
        # Create a grid with 5km spacing (to have overlapping 5km radius searches)
        lat_step = 5 / 111  # ~0.045 degrees
        lng_step = 5 / 62   # ~0.081 degrees
        
        grid_points = []
        
        # Cover area roughly 20km x 20km around center
        for lat_offset in range(-4, 5):  # -20km to +20km in latitude
            for lng_offset in range(-4, 5):  # -20km to +20km in longitude
                point = {
                    'lat': self.riga_center['lat'] + (lat_offset * lat_step),
                    'lng': self.riga_center['lng'] + (lng_offset * lng_step)
                }
                grid_points.append(point)
        
        return grid_points
    
    def save_to_csv(self, filename: str = 'riga_cafes.csv'):
        """Save collected data to CSV file."""
        if not self.all_cafes:
            print("⚠️  No data to save!")
            return
        
        df = pd.DataFrame(self.all_cafes)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"💾 Saved {len(df)} cafes to {filename}")
        print(f"📊 Columns: {len(df.columns)}")
        print(f"📋 Column names: {', '.join(df.columns.tolist())}")
        
    def save_to_database(self, db_name: str = 'riga_cafes.db'):
        """Save collected data to SQLite database."""
        if not self.all_cafes:
            print("⚠️  No data to save!")
            return
        
        df = pd.DataFrame(self.all_cafes)
        engine = create_engine(f'sqlite:///{db_name}')
        df.to_sql('cafes', engine, if_exists='replace', index=False)
        print(f"💾 Saved {len(df)} cafes to database: {db_name}")
        
        # Print schema info
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='cafes';")
        schema = cursor.fetchone()
        conn.close()
        
        print("📋 Database schema created successfully")
    
    def print_statistics(self):
        """Print collection statistics."""
        if not self.all_cafes:
            print("No data collected yet!")
            return
        
        df = pd.DataFrame(self.all_cafes)
        
        print("\n" + "="*60)
        print("📊 COLLECTION STATISTICS")
        print("="*60)
        print(f"Total cafes collected: {len(df)}")
        print(f"Total properties per cafe: {len(df.columns)}")
        print(f"\nRating distribution:")
        print(df['rating'].describe())
        print(f"\nCafes with ratings: {df['rating'].notna().sum()}")
        print(f"Cafes with reviews: {df['user_ratings_total'].notna().sum()}")
        print(f"Cafes with websites: {df['website'].notna().sum()}")
        print(f"Cafes with phone numbers: {df['formatted_phone_number'].notna().sum()}")
        print(f"Cafes with price level: {df['price_level'].notna().sum()}")
        print(f"\nTop 10 highest rated cafes:")
        top_rated = df.nlargest(10, 'rating')[['name', 'rating', 'user_ratings_total', 'vicinity']]
        print(top_rated.to_string(index=False))
        print("="*60 + "\n")


def main():
    """Main execution function."""
    print("=" * 60)
    print("🗺️  RIGA CAFE DATA COLLECTOR")
    print("=" * 60)
    print()
    
    try:
        # Initialize collector
        collector = RigaCafeCollector()
        
        # Collect all cafes
        collector.collect_all_cafes()
        
        # Print statistics
        collector.print_statistics()
        
        # Save data
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_filename = f'riga_cafes_{timestamp}.csv'
        db_filename = f'riga_cafes_{timestamp}.db'
        
        collector.save_to_csv(csv_filename)
        collector.save_to_database(db_filename)
        
        print("\n✅ Data collection completed successfully!")
        print(f"📁 Files created:")
        print(f"   - {csv_filename}")
        print(f"   - {db_filename}")
        
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("Please make sure you have a .env file with GOOGLE_PLACES_API_KEY set.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

