import React, { useState, useEffect, useRef } from 'react';
import { MessageCircle, Send, MapPin, Navigation, Clock, CreditCard, X, Minimize2, Maximize2 } from 'lucide-react';

export default function TransportAIApp() {
  const [chatHistory, setChatHistory] = useState([
    { sender: "bot", text: "👋 Hi! I'm TransportAI. Ask me about routes like 'UCD to Trinity' or 'Dublin Airport to City Centre'!" }
  ]);
  const [message, setMessage] = useState("");
  const [routeData, setRouteData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [chatMinimized, setChatMinimized] = useState(false);
  const [showRouteDetails, setShowRouteDetails] = useState(false);
  const [backendStatus, setBackendStatus] = useState("checking"); // checking, online, offline
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const directionsRendererRef = useRef(null);
  const chatEndRef = useRef(null);

  // Check backend connectivity
  const checkBackendStatus = async () => {
    try {
      const response = await fetch("http://localhost:8000/test-api", {
        method: "GET",
        timeout: 5000
      });
      if (response.ok) {
        setBackendStatus("online");
        return true;
      } else {
        setBackendStatus("offline");
        return false;
      }
    } catch (error) {
      console.error("Backend connection failed:", error);
      setBackendStatus("offline");
      return false;
    }
  };

  // Check backend status on component mount
  useEffect(() => {
    checkBackendStatus();
    // Check every 30 seconds
    const interval = setInterval(checkBackendStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  // Initialize Google Maps
  useEffect(() => {
    if (window.google && mapRef.current && !mapInstanceRef.current) {
      mapInstanceRef.current = new window.google.maps.Map(mapRef.current, {
        center: { lat: 53.3498, lng: -6.2603 }, // Dublin center
        zoom: 12,
        styles: [
          {
            featureType: "transit",
            elementType: "labels.icon",
            stylers: [{ visibility: "on" }]
          }
        ],
        mapTypeControl: false,
        streetViewControl: false,
        fullscreenControl: false
      });
      
      directionsRendererRef.current = new window.google.maps.DirectionsRenderer({
        suppressMarkers: false,
        polylineOptions: {
          strokeColor: "#2563eb",
          strokeWeight: 4
        }
      });
      directionsRendererRef.current.setMap(mapInstanceRef.current);
    }
  }, []);

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatHistory]);

  // Update map when route data changes
  useEffect(() => {
    if (routeData && mapInstanceRef.current && directionsRendererRef.current) {
      const directionsService = new window.google.maps.DirectionsService();
      
      directionsService.route(
        {
          origin: routeData.from_normalized || routeData.from,
          destination: routeData.to_normalized || routeData.to,
          travelMode: window.google.maps.TravelMode.TRANSIT,
        },
        (result, status) => {
          if (status === "OK") {
            directionsRendererRef.current.setDirections(result);
            setShowRouteDetails(true);
          } else {
            console.error("Directions request failed:", status);
          }
        }
      );
    }
  }, [routeData]);

  const handleSendMessage = async () => {
    if (!message.trim()) return;

    // Check if backend is connected
    if (backendStatus === "offline") {
      const newHistory = [...chatHistory, 
        { sender: "user", text: message.trim() },
        { sender: "bot", text: "❌ **Backend Disconnected**\n\nI can't process your request right now. Please:\n1. Make sure the FastAPI server is running\n2. Start it with: `uvicorn main:app --reload --port 8000`\n3. Check http://localhost:8000/test-api" }
      ];
      setChatHistory(newHistory);
      setMessage("");
      return;
    }

    const userMessage = message.trim();
    setMessage("");
    setIsLoading(true);

    // Add user message to chat
    const updatedHistory = [...chatHistory, { sender: "user", text: userMessage }];
    setChatHistory(updatedHistory);

    try {
      // Send to backend
      const response = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: userMessage }),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      // Add bot response to chat
      const newHistory = [...updatedHistory, { sender: "bot", text: data.reply }];
      setChatHistory(newHistory);

      // Check if this was a route request and fetch route data
      if (data.reply.includes("Route from") && data.reply.includes("to")) {
        const routeMatch = data.reply.match(/from (.*?) to (.*?):/i);
        if (routeMatch?.length >= 3) {
          const origin = routeMatch[1].trim();
          const destination = routeMatch[2].trim();

          try {
            const routeResponse = await fetch("http://localhost:8000/route", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ origin, destination }),
            });

            if (routeResponse.ok) {
              const routeJson = await routeResponse.json();
              setRouteData(routeJson);
            } else {
              console.error("Route API failed:", routeResponse.status);
            }
          } catch (routeError) {
            console.error("Route request failed:", routeError);
          }
        }
      }
      
      // Update backend status to online since request succeeded
      setBackendStatus("online");
      
    } catch (error) {
      console.error("Error sending message:", error);
      
      // Update backend status
      setBackendStatus("offline");
      
      let errorMessage = "❌ **Connection Error**\n\n";
      
      if (error.message.includes("Failed to fetch")) {
        errorMessage += "Can't connect to the backend server. Please:\n";
        errorMessage += "1. Make sure FastAPI is running on port 8000\n";
        errorMessage += "2. Start with: `uvicorn main:app --reload --port 8000`\n";
        errorMessage += "3. Check http://localhost:8000/test-api";
      } else if (error.message.includes("HTTP 500")) {
        errorMessage += "Server error. Please check the backend logs for details.";
      } else if (error.message.includes("HTTP 404")) {
        errorMessage += "API endpoint not found. Please check your backend routes.";
      } else {
        errorMessage += `Unexpected error: ${error.message}`;
      }
      
      const errorHistory = [...updatedHistory, { 
        sender: "bot", 
        text: errorMessage
      }];
      setChatHistory(errorHistory);
    }
    
    setIsLoading(false);
  };

  const formatBotMessage = (text) => {
    // Convert simple markdown-like formatting to HTML
    return text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n/g, '<br/>')
      .replace(/•/g, '•');
  };

  return (
    <div className="h-screen w-full relative bg-gray-50">
      {/* Google Maps Container */}
      <div 
        ref={mapRef} 
        className="absolute inset-0 w-full h-full"
      />

      {/* Header */}
      <div className="absolute top-0 left-0 right-0 z-10">
        <div className="bg-white backdrop-blur-sm shadow-lg border-b">
          <div className="flex items-center justify-between px-6 py-4">
            <div className="flex items-center space-x-3">
              <div className="bg-blue-600 p-2 rounded-lg">
                <Navigation className="text-white" />
              </div>
              <div>
                <h1 className="font-bold text-xl text-gray-900">TransportAI</h1>
                <p className="text-sm text-gray-600">Your Irish Transport Assistant</p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <div className="text-right">
                <div className="text-sm font-medium text-gray-900">Dublin, Ireland</div>
                <div className="text-xs text-gray-500 flex items-center">
                  🚌 🚊 🚆 Live Transit Data
                  <span className="ml-2 flex items-center">
                    <div className={`w-2 h-2 rounded-full mr-1 ${
                      backendStatus === "online" ? "bg-green-500" : 
                      backendStatus === "offline" ? "bg-red-500" : "bg-yellow-500"
                    }`}></div>
                    {backendStatus === "online" ? "Connected" : 
                     backendStatus === "offline" ? "Disconnected" : "Connecting..."}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Route Details Panel */}
      {showRouteDetails && routeData && (
        <div className="absolute top-20 right-4 z-20 bg-white rounded-xl shadow-2xl p-4 max-w-sm border">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900 flex items-center">
              <MapPin className="mr-2 text-blue-600" />
              Route Details
            </h3>
            <button
              onClick={() => setShowRouteDetails(false)}
              className="text-gray-400 hover:text-gray-600"
            >
              <X />
            </button>
          </div>
          
          <div className="space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">From:</span>
              <span className="font-medium">{routeData.from}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">To:</span>
              <span className="font-medium">{routeData.to}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600 flex items-center">
                <Clock className="mr-1" />
                Duration:
              </span>
              <span className="font-medium text-blue-600">{routeData.total_duration}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Distance:</span>
              <span className="font-medium">{routeData.total_distance}</span>
            </div>
            {routeData.fare_info?.current_passenger && (
              <div className="pt-2 border-t">
                <div className="flex justify-between">
                  <span className="text-gray-600 flex items-center">
                    <CreditCard className="mr-1" />
                    Leap Card:
                  </span>
                  <span className="font-medium text-green-600">
                    €{routeData.fare_info.current_passenger.leap_fare}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Cash:</span>
                  <span className="font-medium">€{routeData.fare_info.current_passenger.cash_fare}</span>
                </div>
              </div>
            )}
            <div className="pt-2">
              <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                routeData.leap_accepted 
                  ? 'bg-green-100 text-green-800' 
                  : 'bg-red-100 text-red-800'
              }`}>
                {routeData.leap_accepted ? '✅ Leap Card Accepted' : '❌ Leap Card Not Accepted'}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Enhanced Chat Interface */}
      <div className={`absolute bottom-0 left-0 right-0 z-20 transition-all duration-300 ${
        chatMinimized ? 'transform translate-y-full' : ''
      }`}>
        <div className="mx-4 mb-4">
          <div className="bg-white rounded-t-2xl shadow-2xl border max-h-96">
            {/* Chat Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b bg-blue-50 rounded-t-2xl">
              <div className="flex items-center space-x-2">
                <MessageCircle className="text-blue-600" />
                <span className="font-semibold text-gray-900">Chat with TransportAI</span>
                <div className={`w-2 h-2 rounded-full ${
                  backendStatus === "online" ? "bg-green-500 animate-pulse" : 
                  backendStatus === "offline" ? "bg-red-500" : "bg-yellow-500 animate-pulse"
                }`}></div>
              </div>
              <div className="flex items-center space-x-2">
                {backendStatus === "offline" && (
                  <button
                    onClick={checkBackendStatus}
                    className="text-xs bg-red-100 text-red-700 px-2 py-1 rounded hover:bg-red-200"
                  >
                    Retry Connection
                  </button>
                )}
                <button
                  onClick={() => setChatMinimized(!chatMinimized)}
                  className="text-gray-500 hover:text-gray-700 p-1"
                >
                  {chatMinimized ? <Maximize2 /> : <Minimize2 />}
                </button>
              </div>
            </div>

            {/* Enhanced Chat Messages with Better Scrolling */}
            <div className="chat-messages p-4 space-y-3">
              {chatHistory.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.sender === "user" ? "justify-end" : "justify-start"}`}>
                  <div className={`max-w-[85%] p-3 rounded-2xl ${
                    msg.sender === "user" 
                      ? "bg-blue-600 text-white rounded-br-sm" 
                      : "bg-gray-100 text-gray-900 rounded-bl-sm"
                  }`}>
                    {msg.sender === "bot" ? (
                      <div 
                        className="text-sm leading-relaxed whitespace-pre-wrap"
                        dangerouslySetInnerHTML={{ __html: formatBotMessage(msg.text) }}
                      />
                    ) : (
                      <div className="text-sm whitespace-pre-wrap">{msg.text}</div>
                    )}
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 text-gray-900 p-3 rounded-2xl rounded-bl-sm">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Message Input */}
            <div className="border-t bg-gray-50 p-4 rounded-b-2xl">
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSendMessage()}
                  placeholder={
                    backendStatus === "offline" 
                      ? "Backend disconnected - start FastAPI server first" 
                      : "Ask about routes: 'UCD to Trinity' or 'buy tickets'"
                  }
                  className={`flex-1 px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    backendStatus === "offline" 
                      ? "border-red-200 bg-red-50" 
                      : "border-gray-200"
                  }`}
                  disabled={isLoading || backendStatus === "offline"}
                />
                <button
                  onClick={handleSendMessage}
                  disabled={isLoading || !message.trim() || backendStatus === "offline"}
                  className={`px-6 py-3 text-white rounded-xl flex items-center space-x-2 transition-colors ${
                    backendStatus === "offline" 
                      ? "bg-gray-400 cursor-not-allowed" 
                      : "bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  }`}
                >
                  <Send />
                </button>
              </div>
              
              {/* Quick Actions */}
              <div className="flex flex-wrap gap-2 mt-3">
                {[
                  "UCD to Trinity",
                  "Dublin Airport to City Centre", 
                  "Cork to Dublin",
                  "Buy tickets"
                ].map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => setMessage(suggestion)}
                    className="px-3 py-1 text-xs bg-white border border-gray-200 rounded-full hover:bg-gray-50 text-gray-700 transition-colors"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Floating Minimize Button (when chat is minimized) */}
      {chatMinimized && (
        <button
          onClick={() => setChatMinimized(false)}
          className="fixed bottom-6 right-4 bg-blue-600 text-white p-4 rounded-full shadow-2xl hover:bg-blue-700 transition-colors z-30"
        >
          <MessageCircle />
        </button>
      )}
    </div>
  );
}