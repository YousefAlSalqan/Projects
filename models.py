from pydantic import BaseModel
from typing import Optional
class RouteRequest(BaseModel): 
    origin: str
    destination: str
    departure_time: Optional [str] = None
    passenger_type: Optional[str] = "adult"

class MessageInput(BaseModel):
    text:str


