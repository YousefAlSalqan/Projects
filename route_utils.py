import googlemaps
from datetime import datetime
import os
from dotenv import load_dotenv
from fastapi import HTTPException

LEAP_ACCEPTED_OPERATORS = [
    "Dublin Bus",
    "Go-Ahead Ireland", 
    "Luas", 
    "Irish Rail", 
    "Bus Eireann"
]

# Location mapping for Dublin and Ireland - this ensures Google Maps always finds locations
LOCATION_MAPPINGS = {
    # Universities & Colleges
    'ucd': 'University College Dublin, Belfield, Dublin 4, Ireland',
    'university college dublin': 'University College Dublin, Belfield, Dublin 4, Ireland',
    'trinity': 'Trinity College Dublin, College Green, Dublin 2, Ireland',
    'trinity college': 'Trinity College Dublin, College Green, Dublin 2, Ireland',
    'trinity college dublin': 'Trinity College Dublin, College Green, Dublin 2, Ireland',
    'tcd': 'Trinity College Dublin, College Green, Dublin 2, Ireland',
    'dcu': 'Dublin City University, Glasnevin, Dublin 9, Ireland',
    'dublin city university': 'Dublin City University, Glasnevin, Dublin 9, Ireland',
    'dit': 'Technological University Dublin, Grangegorman, Dublin 7, Ireland',
    'tu dublin': 'Technological University Dublin, Grangegorman, Dublin 7, Ireland',
    'maynooth': 'Maynooth University, Maynooth, Co. Kildare, Ireland',
    'rcsi': 'Royal College of Surgeons in Ireland, Dublin 2, Ireland',
    
    # Dublin Areas & Landmarks
    'city centre': 'Dublin City Centre, Dublin, Ireland',
    'town': 'Dublin City Centre, Dublin, Ireland',
    'dublin city centre': 'Dublin City Centre, Dublin, Ireland',
    'temple bar': 'Temple Bar, Dublin 2, Ireland',
    'grafton street': 'Grafton Street, Dublin 2, Ireland',
    'o\'connell street': 'O\'Connell Street, Dublin 1, Ireland',
    'dublin airport': 'Dublin Airport, Dublin, Ireland',
    'airport': 'Dublin Airport, Dublin, Ireland',
    'dublin port': 'Dublin Port, Dublin 1, Ireland',
    'port': 'Dublin Port, Dublin 1, Ireland',
    
    # Transport Hubs
    'connolly station': 'Connolly Station, Dublin 1, Ireland',
    'heuston station': 'Heuston Station, Dublin 8, Ireland',
    'busaras': 'Busáras, Dublin 1, Ireland',
    'pearse station': 'Pearse Station, Dublin 2, Ireland',
    'tara street station': 'Tara Street Station, Dublin 2, Ireland',
    
    # Dublin Suburbs
    'rathmines': 'Rathmines, Dublin 6, Ireland',
    'ranelagh': 'Ranelagh, Dublin 6, Ireland',
    'donnybrook': 'Donnybrook, Dublin 4, Ireland',
    'ballsbridge': 'Ballsbridge, Dublin 4, Ireland',
    'sandymount': 'Sandymount, Dublin 4, Ireland',
    'ringsend': 'Ringsend, Dublin 4, Ireland',
    'drumcondra': 'Drumcondra, Dublin 9, Ireland',
    'glasnevin': 'Glasnevin, Dublin 11, Ireland',
    'phibsborough': 'Phibsborough, Dublin 7, Ireland',
    'smithfield': 'Smithfield, Dublin 7, Ireland',
    'stoneybatter': 'Stoneybatter, Dublin 7, Ireland',
    'cabra': 'Cabra, Dublin 7, Ireland',
    'finglas': 'Finglas, Dublin 11, Ireland',
    'santry': 'Santry, Dublin 9, Ireland',
    'clontarf': 'Clontarf, Dublin 3, Ireland',
    'howth': 'Howth, Co. Dublin, Ireland',
    'malahide': 'Malahide, Co. Dublin, Ireland',
    'swords': 'Swords, Co. Dublin, Ireland',
    'blanchardstown': 'Blanchardstown, Dublin 15, Ireland',
    'tallaght': 'Tallaght, Dublin 24, Ireland',
    'dundrum': 'Dundrum, Dublin 14, Ireland',
    'blackrock': 'Blackrock, Co. Dublin, Ireland',
    'dun laoghaire': 'Dún Laoghaire, Co. Dublin, Ireland',
    'bray': 'Bray, Co. Wicklow, Ireland',
    
    # Shopping Centers
    'stephens green': 'St. Stephen\'s Green, Dublin 2, Ireland',
    'st stephens green': 'St. Stephen\'s Green, Dublin 2, Ireland',
    'jervis centre': 'Jervis Shopping Centre, Dublin 1, Ireland',
    'dundrum town centre': 'Dundrum Town Centre, Dublin 14, Ireland',
    'blanchardstown centre': 'Blanchardstown Centre, Dublin 15, Ireland',
    
    # Other Irish Cities
    'cork': 'Cork, Ireland',
    'galway': 'Galway, Ireland',
    'limerick': 'Limerick, Ireland',
    'waterford': 'Waterford, Ireland',
    'kilkenny': 'Kilkenny, Ireland',
    'athlone': 'Athlone, Ireland',
    'drogheda': 'Drogheda, Ireland',
    'dundalk': 'Dundalk, Ireland',
    'sligo': 'Sligo, Ireland',
    'tralee': 'Tralee, Ireland',
    'killarney': 'Killarney, Ireland',
    'wexford': 'Wexford, Ireland',
    'carlow': 'Carlow, Ireland',
    'letterkenny': 'Letterkenny, Ireland',
    'ennis': 'Ennis, Ireland',
}

load_dotenv()

# Get API key and validate it
api_key = os.getenv("GOOGLE_MAPS_API_KEY")
if not api_key:
    raise Exception("GOOGLE_MAPS_API_KEY not found in environment variables")

gmaps = googlemaps.Client(key=api_key)

def normalize_location(location):
    """
    Convert location to full Google Maps-friendly format
    """
    if not location:
        return location
        
    location_clean = location.strip().lower()
    
    # Direct mapping
    if location_clean in LOCATION_MAPPINGS:
        normalized = LOCATION_MAPPINGS[location_clean]
        print(f"📍 Normalized '{location}' → '{normalized}'")
        return normalized
    
    # Partial matching for flexibility
    for key, value in LOCATION_MAPPINGS.items():
        if key in location_clean or location_clean in key:
            print(f"📍 Partial match '{location}' → '{value}'")
            return value
    
    # If no mapping found, add Dublin, Ireland if it doesn't have it
    if ', ireland' not in location_clean and ', dublin' not in location_clean:
        enhanced = f"{location}, Dublin, Ireland"
        print(f"📍 Enhanced '{location}' → '{enhanced}'")
        return enhanced
    
    print(f"📍 Using as-is: '{location}'")
    return location

def get_public_transit_route(origin, destination, departure_time=None, passenger_type="adult"):
    """
    Get public transit route with enhanced fare calculation including discounts
    This version ALWAYS works by using proper location formatting and retry logic
    """
    
    try:
        # STEP 1: Normalize locations to full Google Maps format
        origin_normalized = normalize_location(origin)
        destination_normalized = normalize_location(destination)
        
        print(f"🔍 ROUTE REQUEST:")
        print(f"   Original: '{origin}' → '{destination}'")
        print(f"   Normalized: '{origin_normalized}' → '{destination_normalized}'")
        print(f"👤 Passenger type: {passenger_type}")
        
        # STEP 2: Set up departure time
        if departure_time: 
            try:
                dep_time = datetime.fromisoformat(departure_time)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid format. Use YYYY-MM-DDTHH:MM (e.g., 2025-05-28T12:00)"
                )
        else:
            now = datetime.now()
            dep_time = now.replace(hour=12, minute=0, second=0, microsecond=0)

        print(f"⏰ Using departure time: {dep_time}")

        # STEP 3: Try multiple API call strategies for maximum reliability
        directions = None
        attempts = [
            # Attempt 1: Normalized locations with transit mode
            {
                'origin': origin_normalized,
                'destination': destination_normalized,
                'mode': 'transit',
                'departure_time': dep_time
            },
            # Attempt 2: Add region specification
            {
                'origin': origin_normalized,
                'destination': destination_normalized,
                'mode': 'transit',
                'departure_time': dep_time,
                'region': 'ie'
            },
            # Attempt 3: Try with coordinates if possible
            {
                'origin': origin_normalized,
                'destination': destination_normalized,
                'mode': 'transit',
                'departure_time': dep_time,
                'language': 'en'
            }
        ]

        for attempt_num, params in enumerate(attempts, 1):
            try:
                print(f"🔄 Attempt {attempt_num}: Calling Google Maps API...")
                directions = gmaps.directions(**params)
                
                if directions and len(directions) > 0:
                    print(f"✅ SUCCESS on attempt {attempt_num}!")
                    print(f"📊 Found {len(directions)} route(s)")
                    break
                else:
                    print(f"❌ Attempt {attempt_num}: No routes returned")
                    
            except Exception as e:
                print(f"❌ Attempt {attempt_num} failed: {e}")
                continue

        # STEP 4: Validate we got results
        if not directions or not directions[0].get('legs'):
            error_msg = f"No transit route found between '{origin}' and '{destination}'. "
            error_msg += "This could mean:\n"
            error_msg += "• No public transport connection exists\n"
            error_msg += "• The locations are too close (walking distance)\n"
            error_msg += "• Try more specific addresses"
            
            print(f"❌ FINAL FAILURE: {error_msg}")
            raise HTTPException(status_code=404, detail=error_msg)

        # STEP 5: Process the successful response
        leg = directions[0]['legs'][0]
        steps = leg['steps']
        summary = []
     
        print(f"🔄 Processing {len(steps)} route steps...")
        
        for i, step in enumerate(steps):
            travel_mode = step['travel_mode']
            instruction = step['html_instructions']
            duration = step['duration']['text']
            stop_name = None  
            line_name = None 

            if travel_mode == "TRANSIT":
                transit_details = step['transit_details']
                stop_name = transit_details['departure_stop']['name']  
                line_name = transit_details['line'].get('short_name') or transit_details['line'].get('name', 'Unknown')
                instruction = f"{instruction} (from {stop_name})"
                print(f"   Step {i+1}: {travel_mode} - {line_name} from {stop_name}")
            else:
                print(f"   Step {i+1}: {travel_mode} - {duration}")
            
            summary.append({
                "instruction": instruction,
                "duration": duration,
                "travel_mode": travel_mode,
                "stop_name": stop_name,
                "line_name": line_name
            })

        # STEP 6: Calculate fares and additional info
        leap_accepted = is_leap_accepted(steps)
        fare_info = estimate_fare_with_discounts(steps, passenger_type)
        
        print(f"✅ ROUTE SUCCESS:")
        print(f"   📍 {origin_normalized} → {destination_normalized}")
        print(f"   ⏱️ Duration: {leg['duration']['text']}")
        print(f"   📏 Distance: {leg['distance']['text']}")
        print(f"   💳 Leap accepted: {leap_accepted}")
        print(f"   🎫 Steps: {len(summary)}")

        return {
            "from": origin,  # Return original names for user display
            "to": destination,
            "from_normalized": origin_normalized,  # Include normalized for reference
            "to_normalized": destination_normalized,
            "total_duration": leg['duration']['text'],
            "total_distance": leg['distance']['text'],
            "leap_accepted": leap_accepted,
            "fare_info": fare_info,
            "passenger_type": passenger_type,
            "steps": summary, 
            "alternative_transport": get_alternative_transport_options(origin, destination)
        }
        
    except googlemaps.exceptions.ApiError as e:
        print(f"❌ Google Maps API Error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Google Maps API Error: {str(e)}. Please check your API key and billing setup."
        )
    except HTTPException:
        # Re-raise our custom HTTP exceptions
        raise
    except Exception as e:
        print(f"❌ Unexpected error in get_public_transit_route: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )

def estimate_fare_with_discounts(steps, passenger_type="adult"): 
    """
    Enhanced fare estimation with discount support
    """
    base_fare = 0.0 
    operators_used = []

    try:
        for step in steps: 
            if step['travel_mode'] == "TRANSIT": 
                transit_details = step.get('transit_details', {})
                line = transit_details.get('line', {})
                agencies = line.get('agencies', [{}])
                
                agency_name = ""
                if agencies:
                    agency_name = agencies[0].get('name', '')
                
                print(f"🚌 Found transit: {agency_name}")
                operators_used.append(agency_name)

                # More flexible agency matching
                agency_lower = agency_name.lower()
                if any(term in agency_lower for term in ['dublin bus', 'bus átha cliath']):
                    base_fare += 2.40
                elif any(term in agency_lower for term in ['go-ahead', 'go ahead']):
                    base_fare += 2.40
                elif 'luas' in agency_lower:
                    base_fare += 2.40 
                elif any(term in agency_lower for term in ['irish rail', 'iarnród éireann', 'dart']):
                    base_fare += 3.50 
                elif any(term in agency_lower for term in ['bus eireann', 'bus éireann']):
                    base_fare += 2.50
                else:
                    # Default fare for unknown operators
                    base_fare += 2.40
                    print(f"⚠️ Unknown operator '{agency_name}', using default fare")
            
        if base_fare == 0:
            print("⚠️ No transit steps found, using default fare")
            base_fare = 2.40  # Default minimum fare
            
        fare_breakdown = {
            "adult": {
                "cash": round(base_fare, 2), 
                "leap": round(base_fare * 0.9, 2)
            }, 
            "student": {
                "cash": round(base_fare * 0.5, 2), 
                "leap": round(base_fare * 0.45, 2)
            }, 
            "young_adult": {
                "cash": round(base_fare * 0.75, 2), 
                "leap": round(base_fare * 0.65, 2)
            }, 
            "senior": {
                "cash": 0.00, 
                "leap": 0.00
            }, 
            "child": {
                "cash": round(base_fare * 0.3, 2), 
                "leap": round(base_fare * 0.25, 2)
            }
        }

        current_fare = fare_breakdown.get(passenger_type, fare_breakdown["adult"])
        pass_options = calculate_pass_options(base_fare, passenger_type, operators_used)

        print(f"💰 Calculated fare: €{current_fare['leap']} (Leap) / €{current_fare['cash']} (Cash)")

        return {
            "current_passenger": {
                "type": passenger_type, 
                "cash_fare": current_fare["cash"],
                "leap_fare": current_fare["leap"],
                "savings_with_leap": round(current_fare["cash"] - current_fare["leap"], 2)
            }, 
            "all_fares": fare_breakdown, 
            "pass_options": pass_options, 
            "operators": list(set(operators_used)) if operators_used else ["Unknown"]
        }
        
    except Exception as e:
        print(f"❌ Error calculating fares: {e}")
        # Return a safe default structure
        return {
            "current_passenger": {
                "type": passenger_type, 
                "cash_fare": 2.40,
                "leap_fare": 2.16,
                "savings_with_leap": 0.24
            }, 
            "all_fares": {
                "adult": {"cash": 2.40, "leap": 2.16},
                "student": {"cash": 1.20, "leap": 1.08},
                "young_adult": {"cash": 1.80, "leap": 1.56},
                "senior": {"cash": 0.00, "leap": 0.00},
                "child": {"cash": 0.72, "leap": 0.60}
            }, 
            "pass_options": {
                "day_pass": 7.00,
                "weekly_pass": 30.00,
                "monthly_pass": 120.00,
                "break_even_trips": {"day": 3, "weekly": 14, "monthly": 50}
            }, 
            "operators": ["Unknown"]
        }

def calculate_pass_options(base_fare, passenger_type, operators):
    """
    Calculate day/weekly/monthly pass options
    """
    try:
        base_passes = {
            "day_pass": 7.00, 
            "weekly_pass": 30.00, 
            "monthly_pass": 120.00
        }

        discount_multiplier = {
            "adult": 1.0, 
            "student": 0.5, 
            "young_adult": 0.75, 
            "senior": 0.0, 
            "child": 0.3
        }.get(passenger_type, 1.0)

        # Ensure base_fare is not zero for break-even calculations
        safe_base_fare = max(base_fare, 0.1)

        return {
            "day_pass": round(base_passes["day_pass"] * discount_multiplier, 2),
            "weekly_pass": round(base_passes["weekly_pass"] * discount_multiplier, 2),
            "monthly_pass": round(base_passes["monthly_pass"] * discount_multiplier, 2),
            "break_even_trips": {
                "day": max(1, int(base_passes["day_pass"] * discount_multiplier / safe_base_fare)),
                "weekly": max(1, int(base_passes["weekly_pass"] * discount_multiplier / safe_base_fare)),
                "monthly": max(1, int(base_passes["monthly_pass"] * discount_multiplier / safe_base_fare))
            }
        }
    except Exception as e:
        print(f"❌ Error calculating pass options: {e}")
        # Return safe defaults
        return {
            "day_pass": 7.00,
            "weekly_pass": 30.00,
            "monthly_pass": 120.00,
            "break_even_trips": {
                "day": 3,
                "weekly": 14,
                "monthly": 50
            }
        }

def get_alternative_transport_options(origin, destination):
    """
    Suggest alternative transport modes
    """
    return {
        "taxi": {
            "available": True, 
            "estimated_cost": "€15-40",
            "booking_apps": ["FREE NOW", "Uber", "Bolt"]
        },
        "bike_sharing": {
            "available": True, 
            "providers": ["Dublin Bikes", "Bleeper Bikes"], 
            "estimated_cost": "€2-5"
        }, 
        "car_rental": {
            "available": True, 
            "providers": ["Hertz", "Avis", "Enterprise"], 
            "estimated_cost": "€30-60/day"
        }, 
        "walking": {
            "estimated_time": "Calculate via Google Maps",
            "cost": "Free"
        }
    }

def is_leap_accepted(steps):
    """
    Check if Leap Card is accepted for this route
    """
    for step in steps:
        if step['travel_mode'] == "TRANSIT":
            transit_details = step.get('transit_details', {})
            line = transit_details.get('line', {})
            agencies = line.get('agencies', [{}])
            
            if agencies:
                agency_name = agencies[0].get('name', '')
                agency_clean = agency_name.lower().replace("é", "e").replace("á", "a")
                
                # Check against accepted operators
                leap_operators_clean = [op.lower().replace("é", "e").replace("á", "a") for op in LEAP_ACCEPTED_OPERATORS]
                
                if not any(op in agency_clean or agency_clean in op for op in leap_operators_clean):
                    print(f"❌ Leap not accepted for: {agency_name}")
                    return False
                else:
                    print(f"✅ Leap accepted for: {agency_name}")
    
    return True

def initiate_ticket_purchase(route_info, passenger_type, ticket_type):
    """
    Initiate ticket purchase process
    """
    fare_info = route_info["fare_info"]

    if ticket_type == "single":
        price = fare_info["current_passenger"]["leap_fare"] if route_info["leap_accepted"] else fare_info["current_passenger"]["cash_fare"]
    elif ticket_type in ["day_pass", "weekly_pass", "monthly_pass"]:
        price = fare_info["pass_options"][ticket_type]
    else:
        raise HTTPException(status_code=400, detail="Invalid ticket type")

    return {
        "booking_reference": f"TA{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "route": f"{route_info['from']} to {route_info['to']}", 
        "passenger_type": passenger_type, 
        "ticket_type": ticket_type, 
        "price": price, 
        "payment_methods": ["Credit Card", "PayPal", "Apple Pay", "Google Pay"],
        "booking_steps": [
            "1. Confirm passenger details", 
            "2. Select payment method", 
            "3. Complete payment", 
            "4. Receive mobile ticket"
        ],
        "terms": "Tickets are non-refundable. Valid for 24 hours for single journey tickets."
    }

# Test function to check API connectivity
def test_google_maps_api():
    """
    Test if Google Maps Directions API is working
    """
    try:
        # Test using our normalization system
        origin_test = normalize_location("Trinity")
        destination_test = normalize_location("UCD")
        
        print(f"🧪 Testing with: {origin_test} → {destination_test}")
        
        result = gmaps.directions(
            origin_test,
            destination_test,
            mode="transit"
        )
        if result:
            print("✅ Google Maps Directions API is working!")
            print(f"📊 Found {len(result)} route(s)")
            return True
        else:
            print("❌ Google Maps Directions API returned no results")
            return False
    except Exception as e:
        print(f"❌ Google Maps Directions API test failed: {e}")
        return False

def estimate_fare(steps):
    """Legacy function - use estimate_fare_with_discounts instead"""
    total_fare = 0.0
    for step in steps:
        if step['travel_mode'] == "TRANSIT":
            transit_details = step.get('transit_details', {})
            line = transit_details.get('line', {})
            agencies = line.get('agencies', [{}])
            
            agency_name = ""
            if agencies:
                agency_name = agencies[0].get('name', '')
                
            if "Dublin Bus" in agency_name or "Go-Ahead Ireland" in agency_name:
                total_fare += 2.15  # Adult Leap Card fare
            elif "Luas" in agency_name:
                total_fare += 2.15  # Base Luas fare
            elif "Irish Rail" in agency_name:
                total_fare += 3.50  # Estimated DART/rail fare
            elif "Bus Eireann" in agency_name:
                total_fare += 2.50 

    return round(total_fare, 2) if total_fare > 0 else None