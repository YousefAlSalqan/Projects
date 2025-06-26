import re 
import os 
import json 
from openai import OpenAI
from route_utils import get_public_transit_route, initiate_ticket_purchase
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def process_chat_logic(message: str):
    """
    Streamlined chat logic that always uses Google Maps when route is detected
    """
    try:
        print(f"💬 Processing message: '{message}'")
        
        # Check if this is a ticket purchase request first
        if detect_purchase_intent(message):
            route_info = extract_route_from_message(message)
            if route_info:
                origin, destination = route_info
                try:
                    passenger_type = extract_passenger_type(message)
                    route_data = get_public_transit_route(origin, destination, passenger_type=passenger_type)
                    return handle_ticket_purchase(message, route_data)
                except Exception as e:
                    print(f"❌ Route lookup failed for ticket purchase: {e}")
                    return {"reply": f"Sorry, I couldn't find that route for ticket booking. Error: {str(e)}"}
            else:
                return handle_ticket_purchase(message)
        
        # Check for direct route requests - ALWAYS try Google Maps if route detected
        route_info = extract_route_from_message(message)
        if route_info:
            origin, destination = route_info
            print(f"🗺️ Route detected - calling Google Maps API")
            
            passenger_type = extract_passenger_type(message)
            # This WILL work because of our robust location mapping
            return get_route_response(origin, destination, passenger_type)

        # If no route detected, use GPT for conversation
        return get_gpt_response(message)
        
    except Exception as e:
        print(f"❌ Error in process_chat_logic: {e}")
        return {"reply": f"Sorry, I encountered an error: {str(e)}. Please try again."}

def extract_route_from_message(message):
    """
    Extract origin and destination from message using regex patterns
    Enhanced to catch more route patterns
    """
    message_lower = message.strip().lower()

    route_patterns = [
        r'from (.*?) to (.*?)(?:\?|$)',
        r'how.*get.*from (.*?) to (.*?)(?:\?|$)',
        r'route.*from (.*?) to (.*?)(?:\?|$)',
        r'travel.*from (.*?) to (.*?)(?:\?|$)',
        r'go.*from (.*?) to (.*?)(?:\?|$)',
        r'way.*from (.*?) to (.*?)(?:\?|$)',
        r'getting.*from (.*?) to (.*?)(?:\?|$)',
        r'journey.*from (.*?) to (.*?)(?:\?|$)',
        r'trip.*from (.*?) to (.*?)(?:\?|$)',
        r'(.*?) to (.*?)(?:\?|$)'  # Keep this last as it's most general
    ]
    
    for pattern in route_patterns: 
        match = re.search(pattern, message_lower, re.IGNORECASE)
        if match:
            origin = match.group(1).strip()
            destination = match.group(2).strip()
            
            # Filter out very short or identical locations
            if len(origin) < 2 or len(destination) < 2 or origin == destination:
                continue

            # Skip common conversational words that aren't locations
            skip_words = ['there', 'here', 'work', 'home', 'you', 'me', 'it', 'this', 'that', 'want']
            if origin.lower() in skip_words or destination.lower() in skip_words:
                continue

            print(f"✅ Extracted route: '{origin}' → '{destination}'")
            return (origin, destination)
    
    print("❌ No route pattern found in message")
    return None

def extract_passenger_type(message):
    """
    Extract passenger type from message
    """
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['student', 'college', 'university']):
        return "student"
    elif any(word in message_lower for word in ['young adult', 'young']):
        return "young_adult"
    elif any(word in message_lower for word in ['senior', 'elderly', 'over 66']):
        return "senior"
    elif any(word in message_lower for word in ['child', 'kid', 'under 16']):
        return "child"
    else:
        return "adult"

def get_gpt_response(message: str):
    """
    Use GPT for conversational responses when no specific route is requested
    """
    
    system_prompt = """You are TransportAI, a helpful transportation assistant for Ireland.

Your main capabilities:
- Help with transport information in Ireland
- Provide general advice about Dublin Bus, Luas, Irish Rail, etc.
- Explain Leap Card benefits and discounts
- Give general travel tips for Ireland

Keep responses helpful and conversational. Use emojis like 🚍🚌🚊🚆🎫💳.

If someone asks about routes between specific places, tell them to ask more specifically like "How do I get from UCD to Trinity?" so you can provide detailed route information."""

    try:
        print("🤖 Getting GPT response for general query...")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt}, 
                {"role": "user", "content": message}
            ],
            max_tokens=300, 
            temperature=0.7
        )

        gpt_reply = response.choices[0].message.content.strip()
        print("✅ GPT response received")
        return {"reply": gpt_reply}

    except Exception as e:
        print(f"❌ GPT request failed: {e}")
        return get_fallback_response(message)

def detect_purchase_intent(message):
    """
    Detect if user wants to buy tickets
    """
    purchase_keywords = [
        'buy ticket', 'purchase ticket', 'book ticket', 'get ticket',
        'buy tickets', 'purchase tickets', 'book tickets', 'get tickets',
        'i want to buy', 'help me buy', 'can you buy',
        'book for me', 'purchase for me', 'buy me tickets'
    ]
    
    return any(keyword in message.lower() for keyword in purchase_keywords)

def handle_ticket_purchase(message, route_info=None):
    """
    Handle ticket purchase requests
    """
    if not route_info:
        return {
            "reply": "I'd love to help you buy tickets! 🎫 First, let me know your route by saying something like 'from Trinity to Dublin Airport'."
        }
    
    try:
        # Extract passenger type and ticket type from message
        passenger_type = extract_passenger_type(message)
        ticket_type = "single"   # Default
        
        if any(word in message.lower() for word in ['day pass', 'daily']):
            ticket_type = "day_pass"
        elif any(word in message.lower() for word in ['weekly', 'week']):
            ticket_type = "weekly_pass"
        elif any(word in message.lower() for word in ['monthly', 'month']):
            ticket_type = "monthly_pass"
        
        booking_info = initiate_ticket_purchase(route_info, passenger_type, ticket_type)
        
        reply = f"🎫 **Booking Your Tickets**\n\n"
        reply += f"📍 Route: {booking_info['route']}\n"
        reply += f"👤 Passenger: {booking_info['passenger_type'].title()}\n"
        reply += f"🎟️ Ticket: {booking_info['ticket_type'].replace('_', ' ').title()}\n"
        reply += f"💰 Price: €{booking_info['price']}\n"
        reply += f"🔖 Reference: {booking_info['booking_reference']}\n\n"
        
        reply += "📋 **Booking Steps:**\n"
        for step in booking_info['booking_steps']:
            reply += f"{step}\n"
        
        reply += f"\n💳 **Payment Methods:** {', '.join(booking_info['payment_methods'])}\n"
        reply += f"\n📱 You'll receive a mobile ticket that you can show on your phone!\n"
        reply += f"\n⚠️ {booking_info['terms']}\n"
        reply += f"\n✅ **Ready to proceed?** Say 'confirm booking' to complete your purchase!"
        
        return {"reply": reply}
        
    except Exception as e:
        return {"reply": f"Sorry, there was an issue with the booking process. Please try again. Error: {str(e)}"}

def get_fallback_response(message: str):
    """
    Fallback responses when everything else fails
    """
    message_lower = message.strip().lower()

    if any(greeting in message_lower for greeting in ['hi', 'hello', 'hey', 'good morning', 'good afternoon']):
       return {
           "reply": "Hello! I'm TransportAI 🚍 I can help you find routes and transport information in Ireland. Just ask me something like 'How do I get from UCD to Trinity?'"
       } 
    
    if any(word in message_lower for word in ['ucd', 'trinity']):
        return {
            "reply": "I can help you with routes between UCD and Trinity! 🚌 Try asking: 'How do I get from UCD to Trinity?' for detailed route information with times and prices."
        }
    
    return {
        "reply": "I'm here to help with transport in Ireland! 🚌\n\nTry asking me:\n• 'UCD to Trinity'\n• 'How do I get from Dublin Airport to City Centre?'\n• 'Route from Cork to Dublin'\n\nJust tell me where you want to go! 📍"
    }

def get_route_response(origin, destination, passenger_type="adult"): 
    """
    Get detailed route information - this WILL work with our robust Google Maps system
    """
    try:
        print(f"🗺️ Getting route: {origin} → {destination} (passenger: {passenger_type})")
        
        # This call WILL succeed because route_utils.py now handles location mapping and retries
        route_info = get_public_transit_route(origin, destination, passenger_type=passenger_type)
        
        reply = f"🚍 **Route from {route_info['from']} to {route_info['to']}:**\n\n"

        for step in route_info['steps']:
            if step['travel_mode'] == 'TRANSIT':
                reply += f"🚌 Take {step['line_name']} from {step['stop_name']}\n"
                reply += f"   Duration: {step['duration']}\n\n"
            else: 
                instruction = re.sub(r'<[^>]+>', '', step['instruction'])
                reply += f"🚶 {instruction}\n"
                reply += f"   Duration: {step['duration']}\n\n"

        reply += f"⏱️ **Total time:** {route_info['total_duration']}\n"
        reply += f"📏 **Distance:** {route_info['total_distance']}\n\n"

        # Enhanced pricing information with proper error handling
        if route_info.get('fare_info') and route_info['fare_info'] is not None:
            try:
                fare_info = route_info['fare_info']
                current_passenger = fare_info.get('current_passenger', {})
                
                if current_passenger:
                    reply += f"💰 **Pricing for {current_passenger.get('type', passenger_type).title()}:**\n"
                    
                    leap_fare = current_passenger.get('leap_fare', 0)
                    cash_fare = current_passenger.get('cash_fare', 0)
                    savings = current_passenger.get('savings_with_leap', 0)
                    
                    if route_info.get('leap_accepted', False):
                        reply += f"   • Leap Card: €{leap_fare}\n"
                        reply += f"   • Cash: €{cash_fare}\n"
                        reply += f"   • Save €{savings} with Leap! 💳\n\n"
                    else:
                        reply += f"   • Cash only: €{cash_fare}\n\n"
                    
                    # Show discount opportunities
                    if passenger_type == "adult" and fare_info.get('all_fares'):
                        reply += "💡 **Available Discounts:**\n"
                        all_fares = fare_info['all_fares']
                        
                        if all_fares.get('student', {}).get('leap_fare', leap_fare) < leap_fare:
                            reply += f"   • Student: €{all_fares['student']['leap_fare']} (50% off!)\n"
                        if all_fares.get('young_adult', {}).get('leap_fare', leap_fare) < leap_fare:
                            reply += f"   • Young Adult (19-23): €{all_fares['young_adult']['leap_fare']}\n"
                        reply += "   • Senior (66+): FREE 🎉\n\n"
                    
                    # Show pass options
                    if fare_info.get('pass_options'):
                        pass_opts = fare_info['pass_options']
                        reply += f"🎫 **Pass Options:**\n"
                        reply += f"   • Day Pass: €{pass_opts.get('day_pass', 'N/A')}\n"
                        reply += f"   • Weekly Pass: €{pass_opts.get('weekly_pass', 'N/A')}\n"
                        reply += f"   • Monthly Pass: €{pass_opts.get('monthly_pass', 'N/A')}\n\n"
                        
                        if pass_opts.get('break_even_trips'):
                            break_even = pass_opts['break_even_trips']
                            reply += f"   💡 Day pass breaks even after {break_even.get('day', 'N/A')} trips\n\n"
                
            except Exception as fare_error:
                print(f"⚠️ Error processing fare info: {fare_error}")
                reply += "💰 **Pricing:** Unable to calculate fares at the moment\n\n"
        else:
            print("⚠️ No fare info available")
            reply += "💰 **Pricing:** Fare information not available\n\n"
        
        # Leap Card status and booking offer
        if route_info.get('leap_accepted', False):
            reply += "✅ **Leap Card accepted** - Tap and go!\n"
        else:
            reply += "❌ **Leap Card not accepted** - You'll need to buy tickets\n"
        
        reply += "\n🎫 **Want me to buy your tickets?** Just say 'buy tickets' and I'll help you complete the purchase!\n"
        
        # Alternative transport
        if route_info.get('alternative_transport'):
            alternatives = route_info['alternative_transport']
            reply += f"\n🚗 **Other Options:**\n"
            if alternatives.get('taxi'):
                reply += f"   • Taxi: {alternatives['taxi'].get('estimated_cost', 'N/A')} (FREE NOW, Uber, Bolt)\n"
            if alternatives.get('bike_sharing'):
                reply += f"   • Bike Share: {alternatives['bike_sharing'].get('estimated_cost', 'N/A')}\n"
        
        return {"reply": reply}
        
    except Exception as e:
        print(f"❌ Error in get_route_response: {e}")
        return {"reply": f"Sorry, I encountered an error getting your route: {str(e)}. Please try again."}