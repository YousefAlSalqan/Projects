 # 🚌 TransportAI - Your Irish Transport Assistant

Taking the bus in a new place can be confusing.<br>
TransportAI lets you ask for directions in plain English and shows the route on a map.<br>
For example, you can ask how to get from UCD to Trinity College.

[See the project overview](https://yousefalsalqan.github.io/projects/#apps) · [Read the routing experiments](https://github.com/YousefAlSalqan/Safety_Routing_Algorithm)

> **AI-powered conversational transport planning for Ireland with real-time route visualization**

TransportAI is a modern web application that combines artificial intelligence with Google Maps integration to provide intelligent transport assistance for Ireland. Users can ask natural language questions about routes and receive detailed information with visual map directions, fare calculations, and ticket booking options.

![TransportAI Demo](https://img.shields.io/badge/Status-Production%20Ready-green) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![React](https://img.shields.io/badge/React-18+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)

## ✨ Features

### 🤖 **AI-Powered Chat Assistant**
- **Natural language processing** for route queries
- **Conversational interface** - ask questions like "UCD to Trinity"
- **Intelligent responses** with context-aware information
- **Multi-modal support** - handles various transport questions

### 🗺️ **Real-Time Route Visualization**
- **Google Maps integration** with live route plotting
- **Transit directions** with step-by-step navigation
- **Interactive map** showing Dublin transport network
- **Route optimization** for public transport

### 💰 **Comprehensive Fare Calculation**
- **Multi-passenger support** - Adult, Student, Senior, Child, Young Adult
- **Leap Card integration** with automatic savings calculation
- **Real-time pricing** for Dublin Bus, Luas, Irish Rail, Bus Éireann
- **Pass options** - Day, Weekly, Monthly passes with break-even analysis

### 🎫 **Ticket Booking Integration**
- **One-click booking** from chat interface
- **Multiple payment methods** - Card, PayPal, Apple Pay, Google Pay
- **Mobile tickets** with QR codes
- **Booking management** with reference tracking

### 🌍 **Ireland-Wide Coverage**
- **Dublin focus** - Complete Dublin Bus, Luas, DART integration
- **National routes** - Irish Rail connections to Cork, Galway, Limerick
- **Location intelligence** - 80+ pre-mapped Irish locations
- **Smart geocoding** with Irish address recognition

## 🏗️ Technology Stack

### **Backend (Python/FastAPI)**
- **FastAPI** - High-performance Python web framework
- **OpenAI GPT** - Conversational AI capabilities
- **Google Maps APIs** - Route planning and geocoding
- **Pydantic** - Data validation and serialization
- **Uvicorn** - ASGI server for production deployment

### **Frontend (React/JavaScript)**
- **React 18** - Modern UI library with hooks
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first styling framework
- **Lucide React** - Beautiful icon library
- **Google Maps JavaScript API** - Interactive map rendering

### **APIs & Services**
- **Google Maps Directions API** - Route calculation
- **Google Maps Geocoding API** - Address resolution
- **Google Maps Places API** - Location search
- **OpenAI API** - GPT-powered conversations
- **Irish Transport APIs** - Real-time data integration

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** with pip
- **Node.js 18+** with npm
- **Google Cloud Platform account** with billing enabled
- **OpenAI API account**

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/transport-ai.git
cd transport-ai
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Configure Google Maps API key in index.html
```

### 4. Configure API Keys

**Create `.env` in backend directory:**
```env
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
OPENAI_API_KEY=your_openai_api_key
```

**Update `frontend/index.html`:**
```html
<script async defer 
  src="https://maps.googleapis.com/maps/api/js?key=YOUR_GOOGLE_MAPS_API_KEY&libraries=places">
</script>
```

### 5. Enable Google Cloud APIs
Go to [Google Cloud Console](https://console.cloud.google.com/apis/library) and enable:
- ✅ Maps JavaScript API
- ✅ Directions API
- ✅ Geocoding API
- ✅ Places API

### 6. Start Development Servers

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Open your browser to:** `http://localhost:3000`

## 📁 Project Structure

```
transport-ai/
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── chat_logic.py        # AI conversation handling
│   ├── route_utils.py       # Google Maps integration
│   ├── models.py            # Pydantic data models
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── main.jsx         # React entry point
│   │   └── index.css        # Tailwind CSS styles
│   ├── index.html           # HTML template
│   ├── package.json         # Node.js dependencies
│   ├── vite.config.js       # Vite configuration
│   └── tailwind.config.js   # Tailwind configuration
└── README.md                # This file
```

## 🔧 Configuration

### Google Maps API Setup

1. **Create Project** in [Google Cloud Console](https://console.cloud.google.com/)
2. **Enable Billing** (required even for free tier)
3. **Enable APIs** listed above
4. **Create API Key** with appropriate restrictions
5. **Set API Key** in both backend `.env` and frontend `index.html`

### OpenAI API Setup

1. **Sign up** at [OpenAI Platform](https://platform.openai.com/)
2. **Generate API Key** in API Keys section
3. **Add to backend** `.env` file
4. **Configure usage limits** as needed

### Environment Variables

**Backend `.env` file:**
```env
# Google Maps API
GOOGLE_MAPS_API_KEY=AIzaSy...

# OpenAI API  
OPENAI_API_KEY=sk-proj-...

# Optional: Custom settings
DEBUG=true
LOG_LEVEL=info
```

## 🧪 API Documentation

### Chat Endpoint
```http
POST /chat
Content-Type: application/json

{
  "text": "UCD to Trinity"
}
```

**Response:**
```json
{
  "reply": "🚍 **Route from UCD to Trinity:**\n\n🚌 Take 145 from UCD..."
}
```

### Route Endpoint
```http
POST /route
Content-Type: application/json

{
  "origin": "UCD",
  "destination": "Trinity",
  "departure_time": "2024-03-15T09:00:00",
  "passenger_type": "adult"
}
```

**Response:**
```json
{
  "from": "UCD",
  "to": "Trinity",
  "total_duration": "25 mins",
  "total_distance": "8.2 km",
  "fare_info": {
    "current_passenger": {
      "leap_fare": 2.15,
      "cash_fare": 2.40
    }
  },
  "steps": [...],
  "leap_accepted": true
}
```

### Health Check
```http
GET /test-api
```

**Response:**
```json
{
  "status": "Google Maps API is working! ✅"
}
```

## 💡 Usage Examples

### Basic Route Query
```
User: "How do I get from UCD to Trinity?"
AI: Shows detailed route with map visualization and fare information
```

### Complex Planning
```
User: "Best way to get from Dublin Airport to city centre with luggage?"
AI: Suggests Airlink Express with reasoning and alternatives
```

### Fare Inquiries
```
User: "How much does it cost for a student to travel from Rathmines to DCU?"
AI: Shows student discounts and Leap Card savings
```

### Ticket Booking
```
User: "Buy tickets from Temple Bar to Malahide"
AI: Initiates booking flow with pricing and payment options
```

## 🚨 Troubleshooting

### Common Issues

**Map not loading:**
- ✅ Check Google Maps API key in `index.html`
- ✅ Verify billing is enabled in Google Cloud
- ✅ Ensure Maps JavaScript API is enabled

**Backend disconnected:**
- ✅ Check FastAPI server is running on port 8000
- ✅ Verify CORS middleware is configured
- ✅ Test endpoint: `http://localhost:8000/test-api`

**Chat not responding:**
- ✅ Check OpenAI API key in `.env`
- ✅ Verify API usage limits not exceeded
- ✅ Check backend logs for errors

**Routes not calculating:**
- ✅ Ensure Directions API is enabled
- ✅ Check API key restrictions
- ✅ Verify location mapping in `route_utils.py`

### Debug Mode

**Enable debug logging:**
```python
# In main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Check browser console** (F12) for frontend errors

**Monitor backend logs** in terminal for API errors

## 🗺️ Roadmap

### Phase 1: Core Features ✅
- [x] Basic route planning
- [x] Google Maps integration
- [x] AI chat interface
- [x] Fare calculations
- [x] Dublin transport coverage

### Phase 2: Enhanced Features 🚧
- [ ] Real-time disruption alerts
- [ ] Multi-language support (Irish/English)
- [ ] Offline capability
- [ ] Advanced trip planning
- [ ] Group booking features

### Phase 3: Expansion 📋
- [ ] Cork and Galway integration
- [ ] Tourist itinerary planning
- [ ] Carbon footprint tracking
- [ ] Integration with ride-sharing
- [ ] Mobile app development

### Phase 4: Enterprise 🎯
- [ ] White-label solutions
- [ ] Corporate travel management
- [ ] API marketplace
- [ ] Advanced analytics
- [ ] Multi-city expansion

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Workflow
1. **Fork** the repository
2. **Create** feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** changes (`git commit -m 'Add amazing feature'`)
4. **Push** to branch (`git push origin feature/amazing-feature`)
5. **Open** Pull Request

### Code Standards
- **Python**: Follow PEP 8, use type hints
- **JavaScript**: Use ES6+, consistent formatting
- **Git**: Conventional commit messages
- **Testing**: Include tests for new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI** for GPT API capabilities
- **Google Maps** for comprehensive mapping services
- **Transport for Ireland** for public transport data
- **Dublin Bus, Luas, Irish Rail** for route information
- **React and FastAPI communities** for excellent frameworks

## 📞 Support & Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/transport-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/transport-ai/discussions)
- **Email**: transport-ai@yourproject.com
- **Twitter**: [@TransportAI_IE](https://twitter.com/TransportAI_IE)

---

**Made with ❤️ for Irish Transport**

*Helping Ireland move smarter, one conversation at a time.* 🇮🇪