import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os

class MaerskAPIClient:
    """
    Maersk API Client for automated shipping quotes and booking
    """
    
    def __init__(self, api_key: str, client_id: str, client_secret: str):
        self.api_key = api_key
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://api.maersk.com"
        self.access_token = None
        
    def authenticate(self) -> bool:
        """
        Authenticate with Maersk API using OAuth2
        """
        auth_url = f"{self.base_url}/oauth2/access_token"
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        try:
            response = requests.post(auth_url, headers=headers, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get("access_token")
            
            print("✅ Successfully authenticated with Maersk API")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_headers(self) -> Dict[str, str]:
        """
        Get headers for API requests
        """
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def search_locations(self, query: str) -> List[Dict]:
        """
        Search for port/location codes
        """
        url = f"{self.base_url}/locations/search"
        
        params = {
            "query": query,
            "type": "port"
        }
        
        try:
            response = requests.get(url, headers=self.get_headers(), params=params)
            response.raise_for_status()
            
            return response.json().get("locations", [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Location search failed: {e}")
            return []
    
    def get_shipping_schedules(self, origin: str, destination: str, 
                             departure_date: str = None) -> List[Dict]:
        """
        Get shipping schedules between two locations
        
        Args:
            origin: Origin port code (e.g., "INMUN" for Mumbai)
            destination: Destination port code (e.g., "USNYC" for New York)
            departure_date: Departure date in YYYY-MM-DD format
        """
        url = f"{self.base_url}/products/ocean-products"
        
        if not departure_date:
            departure_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        params = {
            "collectionOrigin": origin,
            "deliveryDestination": destination,
            "departureDate": departure_date,
            "vesselOperatorCarrierCode": "MAEU"  # Maersk carrier code
        }
        
        try:
            response = requests.get(url, headers=self.get_headers(), params=params)
            response.raise_for_status()
            
            return response.json().get("oceanProducts", [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Schedule search failed: {e}")
            return []
    
    def get_instant_quotes(self, origin: str, destination: str, 
                          container_type: str = "DRY_20", 
                          commodity: str = "FAK") -> List[Dict]:
        """
        Get instant shipping quotes
        
        Args:
            origin: Origin port code
            destination: Destination port code  
            container_type: Container type (DRY_20, DRY_40, etc.)
            commodity: Commodity type
        """
        url = f"{self.base_url}/products/instant-quotes"
        
        payload = {
            "origin": {
                "cityName": origin
            },
            "destination": {
                "cityName": destination
            },
            "containers": [
                {
                    "equipmentType": container_type,
                    "equipmentQuantity": 1
                }
            ],
            "commodity": {
                "commodityType": commodity
            }
        }
        
        try:
            response = requests.post(url, headers=self.get_headers(), json=payload)
            response.raise_for_status()
            
            return response.json().get("quotes", [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Quote request failed: {e}")
            return []
    
    def create_booking_request(self, quote_id: str, booking_details: Dict) -> Dict:
        """
        Create a booking request
        
        Args:
            quote_id: Quote ID from instant quotes
            booking_details: Booking details including shipper, consignee, etc.
        """
        url = f"{self.base_url}/bookings"
        
        payload = {
            "quoteId": quote_id,
            "bookingDetails": booking_details
        }
        
        try:
            response = requests.post(url, headers=self.get_headers(), json=payload)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Booking request failed: {e}")
            return {}

def get_multiple_route_quotes(client: MaerskAPIClient, routes: List[Dict]) -> Dict:
    """
    Get quotes for multiple routes
    
    Args:
        client: Authenticated MaerskAPIClient instance
        routes: List of route dictionaries with origin, destination, etc.
    """
    all_quotes = {}
    
    for route in routes:
        route_name = f"{route['origin']} → {route['destination']}"
        print(f"\n🔍 Getting quotes for: {route_name}")
        
        # Get location codes
        origin_locations = client.search_locations(route['origin'])
        dest_locations = client.search_locations(route['destination'])
        
        if not origin_locations or not dest_locations:
            print(f"❌ Could not find location codes for {route_name}")
            continue
            
        origin_code = origin_locations[0].get('portCode', route['origin'])
        dest_code = dest_locations[0].get('portCode', route['destination'])
        
        # Get quotes
        quotes = client.get_instant_quotes(
            origin=origin_code,
            destination=dest_code,
            container_type=route.get('container_type', 'DRY_40'),
            commodity=route.get('commodity', 'FAK')
        )
        
        all_quotes[route_name] = {
            'origin_code': origin_code,
            'destination_code': dest_code,
            'quotes': quotes
        }
        
        # Display quotes
        if quotes:
            print(f"✅ Found {len(quotes)} quotes:")
            for i, quote in enumerate(quotes[:3], 1):  # Show top 3 quotes
                price = quote.get('totalPrice', {})
                print(f"  {i}. ${price.get('amount', 'N/A')} {price.get('currency', 'USD')}")
                print(f"     Transit: {quote.get('transitTime', 'N/A')} days")
                print(f"     Departure: {quote.get('departureDate', 'N/A')}")
        else:
            print("❌ No quotes found")
    
    return all_quotes

# Example usage
if __name__ == "__main__":
    # Initialize client (you'll need to get these from Maersk Developer Portal)
    client = MaerskAPIClient(
        api_key="your_api_key_here",
        client_id="your_client_id_here", 
        client_secret="your_client_secret_here"
    )
    
    # Authenticate
    if not client.authenticate():
        print("Failed to authenticate. Please check your credentials.")
        exit(1)
    
    # Define routes to get quotes for
    routes = [
        {
            "origin": "Mumbai",
            "destination": "New York", 
            "container_type": "DRY_40",
            "commodity": "FAK"
        },
        {
            "origin": "Chennai", 
            "destination": "Hamburg",
            "container_type": "DRY_40", 
            "commodity": "FAK"
        },
        {
            "origin": "Kolkata",
            "destination": "Rotterdam",
            "container_type": "DRY_20",
            "commodity": "FAK"
        }
    ]
    
    # Get quotes for all routes
    print("🚢 Starting automated Maersk quote retrieval...")
    quotes = get_multiple_route_quotes(client, routes)
    
    # Save results to JSON file
    with open('maersk_quotes.json', 'w') as f:
        json.dump(quotes, f, indent=2, default=str)
    
    print(f"\n✅ Quote retrieval complete! Results saved to maersk_quotes.json")
