import os
import urllib.parse
import urllib.request
import json
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Union, Optional
from fastapi.responses import HTMLResponse

class Tools:
    def __init__(self):
        self.valves = self.Valves()
        self.usage_file = "/app/backend/data/maps_usage.json"

    class Valves(BaseModel):
        GOOGLE_MAPS_API_KEY: str = Field(
            default="", 
            description="Your Google Maps API Key for the Embed and Places (New) APIs."
        )
        GLOBAL_DAILY_LIMIT: int = Field(
            default=50,
            description="Maximum number of map requests the entire system will process per day."
        )

    def _is_limit_exceeded(self) -> bool:
        """Checks if the global daily limit has been exceeded."""
        today = datetime.now().strftime("%Y-%m-%d")
        usage_data = {"date": today, "count": 0}

        if os.path.exists(self.usage_file):
            try:
                with open(self.usage_file, "r") as f:
                    data = json.load(f)
                    if data.get("date") == today:
                        usage_data = data
            except Exception:
                pass

        if usage_data["count"] >= self.valves.GLOBAL_DAILY_LIMIT:
            return True

        usage_data["count"] += 1
        try:
            with open(self.usage_file, "w") as f:
                json.dump(usage_data, f)
        except Exception:
            pass

        return False

    def _render_limit_reached_html(self) -> str:
        """Returns a clear error message for the LLM."""
        return f"TOOL_ERROR: The Global Daily Limit of {self.valves.GLOBAL_DAILY_LIMIT} Google Maps requests has been reached. Inform the user they must try again tomorrow."

    def _render_map_html(self, embed_url: str, external_url: str = None) -> HTMLResponse:
        """
        Refined 500x500px layout with a unique ID for precise CSS targeting.
        Includes an optional external link banner for directions.
        """
        link_html = ""
        if external_url:
            link_html = f"""
            <div style="background: #fff; padding: 10px; text-align: center; border-bottom: 1px solid #ccc; font-family: sans-serif;">
                <a href="{external_url}" target="_blank" rel="noopener noreferrer" style="color: #1a73e8; text-decoration: none; font-weight: bold; display: block;">
                    📍 Open Directions in Google Maps
                </a>
            </div>
            """

        html = f"""
        <!DOCTYPE html>
        <html style="margin: 0; padding: 0; width: 500px; height: 500px; overflow: hidden; background: transparent !important;">
        <body style="margin: 0; padding: 0; width: 500px; height: 500px; background: transparent !important; overflow: hidden; display: block;">
            <div id="google-map-component" style="
                width: 500px; 
                height: 500px; 
                border-radius: 24px; 
                overflow: hidden; 
                position: relative; 
                background: #eee;
                isolation: isolate;
                transform: translateZ(0);
                -webkit-mask-image: -webkit-radial-gradient(white, black);
                display: flex;
                flex-direction: column;
            ">
                {link_html}
                <iframe 
                    src="{embed_url}" 
                    style="width: 500px; flex-grow: 1; border: 0; display: block; vertical-align: middle; background: transparent !important;" 
                    allowfullscreen 
                    loading="lazy">
                </iframe>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html, headers={"Content-Disposition": "inline"})

    def show_map(self, location: str) -> HTMLResponse:
        """ Displays a map for a single specific location. """
        if not self.valves.GOOGLE_MAPS_API_KEY: return HTMLResponse("Error: API Key missing.")
        if self._is_limit_exceeded(): return self._render_limit_reached_html()

        query_param = urllib.parse.quote(location)
        try:
            places_url = "https://places.googleapis.com/v1/places:searchText"
            headers = {"Content-Type": "application/json", "X-Goog-Api-Key": self.valves.GOOGLE_MAPS_API_KEY, "X-Goog-FieldMask": "places.id"}
            body = json.dumps({"textQuery": location}).encode("utf-8")
            req = urllib.request.Request(places_url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=5) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                if "places" in res_data and res_data["places"]:
                    query_param = f"place_id:{res_data['places'][0]['id']}"
        except: pass

        embed_url = f"https://www.google.com/maps/embed/v1/place?key={self.valves.GOOGLE_MAPS_API_KEY}&q={query_param}"
        return self._render_map_html(embed_url)

    def search_nearby(self, query: str) -> HTMLResponse:
        """ Finds multiple businesses or categories (e.g., 'sushi in Tokyo'). """
        if not self.valves.GOOGLE_MAPS_API_KEY: return HTMLResponse("Error: API Key missing.")
        if self._is_limit_exceeded(): return self._render_limit_reached_html()
        url = f"https://www.google.com/maps/embed/v1/search?key={self.valves.GOOGLE_MAPS_API_KEY}&q={urllib.parse.quote(query)}"
        return self._render_map_html(url)

    def show_directions(self, origin: str, destination: str) -> HTMLResponse:
        """ 
        Shows route between two specific points. 
        :param origin: Start point.
        :param destination: End point.
        """
        if not self.valves.GOOGLE_MAPS_API_KEY: return HTMLResponse("Error: API Key missing.")
        if self._is_limit_exceeded(): return HTMLResponse(self._render_limit_reached_html())
        
        encoded_origin = urllib.parse.quote(origin)
        encoded_dest = urllib.parse.quote(destination)
        external_url = f"https://www.google.com/maps/dir/?api=1&origin={encoded_origin}&destination={encoded_dest}"
        embed_url = f"https://www.google.com/maps/embed/v1/directions?key={self.valves.GOOGLE_MAPS_API_KEY}&origin={encoded_origin}&destination={encoded_dest}"
        
        return self._render_map_html(embed_url, external_url=external_url)
