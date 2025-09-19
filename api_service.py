from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import httpx
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from maersk_scraper import MaerskScraper

load_dotenv()

app = FastAPI(title="Maersk Shipping Quotes API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RouteRequest(BaseModel):
    origin: str
    destination: str
    container_type: str = "DRY_40"
    commodity: str = "FAK"
    cargo_weight: Optional[int] = 15000
    departure_date: Optional[str] = None

class QuoteResponse(BaseModel):
    route: str
    origin_code: str
    destination_code: str
    quotes: List[Dict]
    status: str
    timestamp: str

class MaerskAPIService:
    def __init__(self):
        self.consumer_key = os.getenv("MAERSK_CONSUMER_KEY")
        self.app_id = os.getenv("MAERSK_APP_ID")
        self.client_secret = os.getenv("MAERSK_CLIENT_SECRET")
        self.auth_base_url = "https://api.maersk.com"
        self.offers_base_url = "https://api.productmanagement.maersk.com"
        self.access_token = None
        
    async def authenticate(self):
        """Authenticate with Maersk API"""
        auth_url = f"{self.auth_base_url}/customer-identity/oauth/v2/access_token"

        data = {
            "grant_type": "client_credentials",
            "client_id": self.app_id,
            "client_secret": self.client_secret
        }

        headers = {
            "Consumer-Key": self.consumer_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(auth_url, data=data, headers=headers)
                response.raise_for_status()
                token_data = response.json()
                self.access_token = token_data.get("access_token")
                print(f"Authentication successful: {self.access_token[:20]}...")
                return True
            except Exception as e:
                print(f"Authentication failed: {e}")
                return False
    
    async def get_quotes(self, route_request: RouteRequest) -> Dict:
        """Get shipping quotes for a route using web scraping - REAL DATA ONLY"""
        try:
            print(f"🚢 Scraping quotes for {route_request.origin} → {route_request.destination}")

            # Use Selenium to scrape quotes from Maersk website
            with MaerskScraper(headless=True) as scraper:
                result = scraper.get_quotes(
                    origin=route_request.origin,
                    destination=route_request.destination,
                    container_type=self._map_container_type_for_scraper(route_request.container_type),
                    departure_date=route_request.departure_date
                )

                if result["status"] == "error":
                    raise HTTPException(status_code=503, detail=f"Failed to scrape real quotes from Maersk website: {result.get('error', 'Scraping error')}")

                # Only return data if we actually got real quotes
                if not result.get("quotes") or len(result["quotes"]) == 0:
                    raise HTTPException(status_code=404, detail="No quotes found on Maersk website for this route")

                # Transform scraper result to our API format
                return self._transform_scraper_result(result, route_request)

        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise
        except Exception as e:
            print(f"Scraping failed: {e}")
            raise HTTPException(status_code=503, detail=f"Unable to scrape real quotes from Maersk website: {str(e)}")

    def _map_container_type_for_scraper(self, container_type: str) -> str:
        """Map API container types to scraper format"""
        mapping = {
            "DRY_20": "20ft",
            "DRY_40": "40ft",
            "DRY_40_HC": "40ft HC",
            "REEFER_40": "40ft Reefer"
        }
        return mapping.get(container_type, "40ft")

    def _transform_scraper_result(self, scraper_result: Dict, route_request: RouteRequest) -> Dict:
        """Transform scraper result to our API response format"""
        quotes = []

        for quote in scraper_result.get("quotes", []):
            api_quote = {
                "departure_date": quote.get("departure_date"),
                "arrival_date": quote.get("arrival_date"),
                "vessel": quote.get("vessel_name", "Unknown Vessel"),
                "voyage": quote.get("voyage", "N/A"),
                "transit_time": quote.get("transit_time", "N/A"),
                "price": quote.get("price", {"amount": 0, "currency": "USD"}),
                "gate_in_deadline": None,
                "service_type": quote.get("service_type", "Maersk Spot")
            }
            quotes.append(api_quote)

        return {
            "route": f"{route_request.origin} → {route_request.destination}",
            "origin_code": self._get_port_code(route_request.origin),
            "destination_code": self._get_port_code(route_request.destination),
            "quotes": quotes,
            "container_type": route_request.container_type,
            "commodity": route_request.commodity,
            "scrape_timestamp": scraper_result.get("timestamp"),
            "data_source": "maersk_website_scraping"
        }

    def _get_port_code(self, port_name: str) -> str:
        """Map port names to RKST codes"""
        port_mapping = {
            "Bengaluru (KARNATAKA), India": "INBLR",
            "Bangalore": "INBLR",
            "Jebel Ali, United Arab Emirates": "AEJEA",
            "Dubai": "AEJEA",
            "Jawaharlal Nehru (MAHARASHTRA), India": "INMUN",
            "Mumbai": "INMUN",
            "Newark (New Jersey), United States": "USNYC",
            "New York": "USNYC"
        }

        # Try exact match first
        for key, code in port_mapping.items():
            if key.lower() in port_name.lower() or port_name.lower() in key.lower():
                return code

        # Default fallback
        return "INMUN"


# Initialize service
maersk_service = MaerskAPIService()

@app.get("/")
async def root():
    return {"message": "Maersk Shipping Quotes API", "version": "1.0.0"}

@app.post("/quotes/single", response_model=QuoteResponse)
async def get_single_route_quote(route_request: RouteRequest):
    """Get quotes for a single shipping route"""
    try:
        result = await maersk_service.get_quotes(route_request)
        
        return QuoteResponse(
            route=result["route"],
            origin_code=result["origin_code"],
            destination_code=result["destination_code"], 
            quotes=result["quotes"],
            status="success",
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get quotes: {str(e)}")

@app.post("/quotes/multiple")
async def get_multiple_route_quotes(routes: List[RouteRequest]):
    """Get quotes for multiple shipping routes"""
    try:
        results = []
        
        for route in routes:
            result = await maersk_service.get_quotes(route)
            results.append({
                "route": result["route"],
                "origin_code": result["origin_code"],
                "destination_code": result["destination_code"],
                "quotes": result["quotes"],
                "status": "success",
                "timestamp": datetime.now().isoformat()
            })
            
        return {
            "total_routes": len(results),
            "results": results,
            "status": "success",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get quotes: {str(e)}")

@app.get("/quotes/popular-routes")
async def get_popular_routes_quotes():
    """Get quotes for popular shipping routes from India"""
    popular_routes = [
        RouteRequest(origin="Mumbai", destination="New York"),
        RouteRequest(origin="Chennai", destination="Hamburg"), 
        RouteRequest(origin="Kolkata", destination="Rotterdam"),
        RouteRequest(origin="Mumbai", destination="Los Angeles"),
        RouteRequest(origin="Chennai", destination="Singapore")
    ]
    
    results = []
    for route in popular_routes:
        try:
            result = await maersk_service.get_quotes(route)
            results.append({
                "route": result["route"],
                "best_quote": min(result["quotes"], key=lambda x: x["price"]["amount"]),
                "total_options": len(result["quotes"])
            })
        except Exception as e:
            results.append({
                "route": f"{route.origin} → {route.destination}",
                "error": str(e),
                "status": "failed"
            })
    
    return {
        "popular_routes": results,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Maersk Quotes API"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
