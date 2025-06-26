import re 
from route_utils import get_public_transit_route

def process_chat_logic(message:str):
    match = re.search(r'from (.*?) to (.*)', message, re.IGNORECASE)

    if not match: 
        return{
            "reply": "Please say something like UCD to Trinity"
        }
    
    origin = match.group(1).strip()
    destination = match.group(2).strip()

    try:
        route_info = get_public_transit_route(origin, destination)
    except Exception as e:
        return{"reply":f"sorry I couldn't get the route. Error: {str(e)}"}
    
    reply = f"🚍 Route from {origin} to {destination}:\n"
    for step in route_info['steps']:
        if step['travel_mode'] == 'TRANSIT':
            reply += f"➡️ {step['line_name']} from {step['stop_name']} — {step['instruction']} ({step['duration']})"
        else:
            reply += f"➡️ {step['instruction']} ({step['duration']})\n"
    reply += f"\nTotal time: {route_info['total_duration']}\n"
    if route_info['Leap_Accepted']:
        reply += "✅ Leap Card Accepted"
    else:
        reply += "❌ Leap Card not accepted. Would you like to book a ticket?"
    
    return{"reply":reply} 