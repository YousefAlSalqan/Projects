from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # ADD THIS LINE
from models import RouteRequest, MessageInput
from route_utils import get_public_transit_route 
from chat_logic import process_chat_logic

app = FastAPI()

# ADD CORS MIDDLEWARE - THIS IS CRITICAL FOR FRONTEND CONNECTION
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

@app.post("/route")
def route(data: RouteRequest):
    return get_public_transit_route(
        data.origin, 
        data.destination,
        data.departure_time, 
        data.passenger_type
        )

@app.post("/chat")
def chat_response(message: MessageInput):
    return process_chat_logic(message.text)

@app.get("/test-api")
def test_api():
    from route_utils import test_google_maps_api
    if test_google_maps_api():
        return {"status": "Google Maps API is working! ✅"}
    else:
        return {"status": "Google Maps API is NOT working ❌"}