# Import logging, Flask helpers, and requests for calling the weather APIs
import logging

from flask import Flask, jsonify, render_template, request
import requests

# Configure basic application logging for warnings and upstream API errors
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize the Flask application
app = Flask(__name__)

# Open-Meteo API endpoints (free to use, no API key required)
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 10

# Input validation limits for city names
MAX_CITY_LENGTH = 100
ALLOWED_CITY_PUNCTUATION = set(" -'.,")

# Map Open-Meteo WMO weather codes to beginner-friendly descriptions
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Light rain showers",
    81: "Rain showers",
    82: "Heavy rain showers",
    85: "Light snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def describe_weather_code(code):
    """Convert a numeric WMO weather code into a readable weather description."""
    return WEATHER_CODES.get(code, "Unknown weather")


def fetch_city_coordinates(city):
    """Look up a city's coordinates and country using the Open-Meteo Geocoding API."""
    response = requests.get(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "en"},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        return None
    return results[0]


def fetch_weather_data(latitude, longitude):
    """Fetch current weather and a 5-day forecast from the Open-Meteo Forecast API."""
    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "forecast_days": 5,
            "timezone": "auto",
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()


def build_weather_response(location, weather_data):
    """Format the geocoding and forecast payloads into clean JSON for the frontend."""
    current = weather_data.get("current", {})
    daily = weather_data.get("daily", {})

    dates = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    daily_codes = daily.get("weather_code", [])

    # Combine daily parallel arrays into a list of day dictionaries
    forecast = []
    for index, (date, temp_max, temp_min) in enumerate(zip(dates, max_temps, min_temps)):
        day_entry = {
            "date": date,
            "temp_max": temp_max,
            "temp_min": temp_min,
        }
        if index < len(daily_codes):
            day_code = daily_codes[index]
            day_entry["weather_code"] = day_code
            day_entry["description"] = describe_weather_code(day_code)
        forecast.append(day_entry)

    current_code = current.get("weather_code")
    return {
        "city": location.get("name", ""),
        "country": location.get("country", ""),
        "current": {
            "temperature": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
            "weather_code": current_code,
            "description": describe_weather_code(current_code),
        },
        "daily": forecast,
    }


def validate_city_name(raw_city):
    """Trim spaces and reject overly long or unsafe city name inputs."""
    city = (raw_city or "").strip()
    if not city:
        return None, "Please provide a city name."
    if len(city) > MAX_CITY_LENGTH:
        return None, f"City name must be {MAX_CITY_LENGTH} characters or fewer."
    if not all(ch.isalpha() or ch in ALLOWED_CITY_PUNCTUATION for ch in city):
        return None, "City name contains invalid characters."
    if not any(ch.isalpha() for ch in city):
        return None, "Please provide a valid city name."
    return " ".join(city.split()), None


def parse_coordinates():
    """Read and validate latitude and longitude query parameters from the request."""
    raw_lat = (request.args.get("lat") or request.args.get("latitude") or "").strip()
    raw_lon = (request.args.get("lon") or request.args.get("longitude") or "").strip()
    if not raw_lat or not raw_lon:
        return None, None, "Both latitude and longitude are required."

    try:
        latitude = float(raw_lat)
        longitude = float(raw_lon)
    except ValueError:
        return None, None, "Latitude and longitude must be valid numbers."

    # Check standard geographic bounds (also rejects NaN and Inf)
    if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
        return None, None, "Latitude or longitude is out of range."

    return latitude, longitude, None


def run_weather_lookup(action):
    """Run an upstream weather lookup and map network/API errors to JSON responses."""
    try:
        return action()
    except requests.exceptions.Timeout as exc:
        logger.error("Weather API request timed out: %s", exc)
        return jsonify({"error": "Weather service timed out. Please try again."}), 504
    except requests.exceptions.RequestException as exc:
        logger.error("Weather API request failed: %s", exc)
        return jsonify({"error": "Unable to reach the weather service right now."}), 502
    except ValueError as exc:
        logger.error("Weather API returned invalid JSON: %s", exc)
        return jsonify({"error": "Received invalid data from the weather service."}), 502


# Define the home route ("/") that renders the main Weather App page
@app.route("/")
def home():
    # Look for index.html inside the templates/ folder and return it
    return render_template("index.html")


# Define the JSON API route ("/api/weather?city=<name>")
@app.route("/api/weather")
def get_weather():
    # Validate and trim the "city" query parameter
    city, error_message = validate_city_name(request.args.get("city"))
    if error_message:
        logger.warning("Rejected invalid city input: %s", error_message)
        return jsonify({"error": error_message}), 400

    def lookup_by_city():
        # Step 1: Convert city name to latitude and longitude
        location = fetch_city_coordinates(city)
        if location is None:
            logger.info("City not found: %s", city)
            return jsonify({"error": f"City '{city}' was not found."}), 404

        # Step 2: Fetch current weather and 5-day forecast for those coordinates
        weather_data = fetch_weather_data(location["latitude"], location["longitude"])
        return jsonify(build_weather_response(location, weather_data)), 200

    return run_weather_lookup(lookup_by_city)


# Define the JSON API route ("/api/weather/coordinates?lat=<lat>&lon=<lon>")
@app.route("/api/weather/coordinates")
def get_weather_by_coordinates():
    """Return current weather and 5-day forecast for browser geolocation coordinates."""
    latitude, longitude, error_message = parse_coordinates()
    if error_message:
        logger.warning("Rejected invalid coordinates: %s", error_message)
        return jsonify({"error": error_message}), 400

    def lookup_by_coordinates():
        location = {
            "name": "Your Location",
            "country": f"{latitude:.2f}°, {longitude:.2f}°",
        }
        weather_data = fetch_weather_data(latitude, longitude)
        return jsonify(build_weather_response(location, weather_data)), 200

    return run_weather_lookup(lookup_by_coordinates)


# Start the development server only when this file is run directly
if __name__ == "__main__":
    # debug=True reloads the server automatically when code changes
    app.run(host="127.0.0.1", port=5000, debug=True)
