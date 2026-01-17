from mcp.server.fastmcp import FastMCP
import requests,os
from dotenv import load_dotenv

load_dotenv()
mcp = FastMCP("TravelServer", port=8001)

@mcp.tool()
def get_real_flights(origin:str,distination:str,flight_date: str = None):
    """Returns flight price estimates for a given route and date."""
    url = "https://api.aviationstack.com/v1/flights"
    params={
        'access_key': os.getenv("API_KEY"),
        'dep_iata': origin,
        'arr_iata': distination,
        'flight_date': flight_date
    }
    try:
        response = requests.get(url,params=params,timeout=10)
        response.raise_for_status()
        data = response.json()

        fights = data.get('data',[])
        if not fights:
            return "No fights found for the given route."
        
        fights_info = []
        for fight in fights:
            fight_info = {
                'departure': fight.get('departure'),
                'arrival': fight.get('arrival'),
                'airline': fight.get('airline'),
                'price': fight.get('price')
            }
            fights_info.append(fight_info)
        
        return fights_info
       
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    # Run the server using SSE transport
    mcp.run(transport="sse")