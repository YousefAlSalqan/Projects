# debug_api.py - Run this to debug your Google Maps API setup

import os
import googlemaps
from dotenv import load_dotenv
import requests

def debug_google_maps_api():
    """
    Comprehensive debugging for Google Maps API issues
    """
    print("🔍 DEBUGGING GOOGLE MAPS API SETUP")
    print("=" * 50)
    
    # Step 1: Check .env file loading
    print("\n1️⃣ CHECKING .ENV FILE:")
    load_dotenv()
    
    # Check if .env file exists
    env_exists = os.path.exists('.env')
    print(f"   📁 .env file exists: {'✅' if env_exists else '❌'}")
    
    if env_exists:
        with open('.env', 'r') as f:
            content = f.read()
            has_gmaps_key = 'GOOGLE_MAPS_API_KEY' in content
            print(f"   🔑 Contains GOOGLE_MAPS_API_KEY: {'✅' if has_gmaps_key else '❌'}")
    
    # Step 2: Check environment variable
    print("\n2️⃣ CHECKING ENVIRONMENT VARIABLE:")
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    
    if api_key:
        print(f"   ✅ API key found!")
        print(f"   📏 Length: {len(api_key)} characters")
        print(f"   🔤 First 10 chars: {api_key[:10]}...")
        print(f"   🔤 Last 10 chars: ...{api_key[-10:]}")
        
        # Basic format check
        if api_key.startswith('AIza'):
            print(f"   ✅ Key format looks correct (starts with 'AIza')")
        else:
            print(f"   ❌ Key format suspicious (doesn't start with 'AIza')")
    else:
        print(f"   ❌ API key NOT found in environment!")
        return False
    
    # Step 3: Test with direct HTTP request
    print("\n3️⃣ TESTING WITH DIRECT HTTP REQUEST:")
    test_url = f"https://maps.googleapis.com/maps/api/geocode/json?address=Dublin,Ireland&key={api_key}"
    
    try:
        response = requests.get(test_url, timeout=10)
        print(f"   📡 HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            status = data.get('status', 'UNKNOWN')
            print(f"   📊 Google API Status: {status}")
            
            if status == 'OK':
                print(f"   ✅ HTTP request successful!")
                print(f"   📍 Found {len(data.get('results', []))} results for Dublin")
            elif status == 'REQUEST_DENIED':
                error_message = data.get('error_message', 'No error message')
                print(f"   ❌ REQUEST DENIED: {error_message}")
            else:
                print(f"   ❌ API returned status: {status}")
        else:
            print(f"   ❌ HTTP request failed with status {response.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"   ❌ Request timed out")
    except Exception as e:
        print(f"   ❌ HTTP request error: {e}")
    
    # Step 4: Test with googlemaps library
    print("\n4️⃣ TESTING WITH GOOGLEMAPS LIBRARY:")
    try:
        gmaps = googlemaps.Client(key=api_key)
        result = gmaps.geocode("Dublin, Ireland")
        
        if result:
            print(f"   ✅ googlemaps library working!")
            print(f"   📍 Found {len(result)} geocoding results")
        else:
            print(f"   ❌ googlemaps library returned no results")
            
    except googlemaps.exceptions.ApiError as e:
        print(f"   ❌ googlemaps API Error: {e}")
    except Exception as e:
        print(f"   ❌ googlemaps library error: {e}")
    
    # Step 5: Test Directions API specifically
    print("\n5️⃣ TESTING DIRECTIONS API:")
    try:
        gmaps = googlemaps.Client(key=api_key)
        directions = gmaps.directions(
            "Trinity College Dublin, Ireland",
            "University College Dublin, Ireland",
            mode="transit"
        )
        
        if directions:
            print(f"   ✅ Directions API working!")
            print(f"   🚌 Found {len(directions)} route(s)")
        else:
            print(f"   ❌ Directions API returned no routes")
            
    except googlemaps.exceptions.ApiError as e:
        print(f"   ❌ Directions API Error: {e}")
    except Exception as e:
        print(f"   ❌ Directions API error: {e}")
    
    # Step 6: Recommendations
    print("\n6️⃣ RECOMMENDATIONS:")
    print("   If you see errors above, try:")
    print("   • Check API key restrictions in Google Cloud Console")
    print("   • Make sure Directions API is enabled")
    print("   • Try creating a new unrestricted API key for testing")
    print("   • Verify billing account is linked to the correct project")
    
    print("\n" + "=" * 50)
    print("🏁 DEBUGGING COMPLETE")

if __name__ == "__main__":
    debug_google_maps_api()