## Assumption Made
- this project will only be deployed locally. therefore: 
  - limit is only applied globally 
  - default set to 50 only to avoid the monthly limit for free tier
  - each deployment will have their own API key


- integration is only made with Google Maps API. therefore, the functionality is only tested to be reliable for:
    - specific place name search
    - nearby search of a point of interest
    - direction from point A to point B
  
  if user had a typo, reliability will go down because the LLM won't do any web search to look for the correct name. 
  
- device location reliability dependant on Open WebUI location handling, hence using keyword like `find food near me` may result in inaccurate location result

## Prerequisites
1.  **Docker & Docker Compose** installed.
2.  **Ollama** installed and running on the host machine.
3.  **Google Cloud API Key** with the following APIs enabled:
    *   Maps Embed API
    *   Places API (New)
    *   Directions API



## Initial Setup

### 1. Configure Ollama for Docker
Ollama must listen on all interfaces to be reachable by the Open WebUI container.
1.  Run `sudo systemctl edit ollama.service`.
2.  Add the following:
    ```ini
    [Service]
    Environment="Ollama_HOST=0.0.0.0"
    ```
3.  Reload and restart:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart ollama
    ```

### 2. Deploy the Stack
Run the following command in this directory:
```bash
docker compose up -d
```
Access the interface at: `http://localhost:3000`



##  Tool Installation

1.  Open **Open WebUI** -> **Workspace** -> **Tools**.
2.  Click **Create Tool** (+ icon).
3.  Copy the entire content of `google_maps_tool.py` from this repository and paste it into the editor.
4.  **Save** the tool.
5.  **Configure API Key**:
    *   Click the **Settings (gear icon)** for the Google Maps tool.
    *   In the **Valves** section, paste your `GOOGLE_MAPS_API_KEY`.
    *   (Optional) Adjust the `GLOBAL_DAILY_LIMIT` (Default: 50).

*   **Single Location**: "Show me a map of the Eiffel Tower."
*   **Nearby Search**: "Find some good pizza places in Tokyo."
*   **Directions**: "How do I get from London to Manchester?" (Click the provided link to open in a new tab if you are on Firefox).
