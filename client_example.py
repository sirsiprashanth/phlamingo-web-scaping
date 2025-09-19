import requests
import json
from datetime import datetime

class MaerskQuotesClient:
    """
    Client for interacting with your Maersk Quotes API service
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        
    def get_single_quote(self, origin: str, destination: str, 
                        container_type: str = "DRY_40", 
                        commodity: str = "FAK") -> dict:
        """Get quotes for a single route"""
        
        payload = {
            "origin": origin,
            "destination": destination,
            "container_type": container_type,
            "commodity": commodity
        }
        
        response = requests.post(f"{self.base_url}/quotes/single", json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_multiple_quotes(self, routes: list) -> dict:
        """Get quotes for multiple routes"""
        
        response = requests.post(f"{self.base_url}/quotes/multiple", json=routes)
        response.raise_for_status()
        return response.json()
    
    def get_popular_routes(self) -> dict:
        """Get quotes for popular routes"""
        
        response = requests.get(f"{self.base_url}/quotes/popular-routes")
        response.raise_for_status()
        return response.json()

# Example usage
if __name__ == "__main__":
    client = MaerskQuotesClient()
    
    print("🚢 Testing Maersk Quotes API Client\n")
    
    # Test 1: Single route quote
    print("1. Getting quote for Mumbai → New York:")
    try:
        quote = client.get_single_quote("Mumbai", "New York")
        print(f"   Route: {quote['route']}")
        print(f"   Available quotes: {len(quote['quotes'])}")
        
        best_quote = min(quote['quotes'], key=lambda x: x['price']['amount'])
        print(f"   Best price: ${best_quote['price']['amount']} USD")
        print(f"   Departure: {best_quote['departure_date']}")
        print(f"   Transit time: {best_quote['transit_time']}")
        
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 2: Multiple routes
    print("2. Getting quotes for multiple routes:")
    routes = [
        {"origin": "Mumbai", "destination": "New York"},
        {"origin": "Chennai", "destination": "Hamburg"},
        {"origin": "Kolkata", "destination": "Rotterdam"}
    ]
    
    try:
        results = client.get_multiple_quotes(routes)
        print(f"   Total routes processed: {results['total_routes']}")
        
        for result in results['results']:
            best_quote = min(result['quotes'], key=lambda x: x['price']['amount'])
            print(f"   {result['route']}: ${best_quote['price']['amount']} USD")
            
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 3: Popular routes
    print("3. Getting popular routes quotes:")
    try:
        popular = client.get_popular_routes()
        
        for route in popular['popular_routes']:
            if 'best_quote' in route:
                print(f"   {route['route']}: ${route['best_quote']['price']['amount']} USD")
                print(f"      ({route['total_options']} options available)")
            else:
                print(f"   {route['route']}: {route.get('error', 'No data')}")
                
    except Exception as e:
        print(f"   Error: {e}")
    
    print(f"\n✅ API testing completed at {datetime.now()}")
