# Weather App

A clean, beginner-friendly full-stack weather website built with **Python Flask** and **vanilla HTML, CSS, and JavaScript**. It fetches live conditions and a 5-day forecast from the free [Open-Meteo](https://open-meteo.com/) APIs—no API key required.

## Features

- **City Search**: Search any city (pressing **Enter** or clicking **Search**) with input trimming, length checks, and safe-character validation.
- **Live Current Weather**: Displays city, country, weather icon, temperature, weather description, humidity, and wind speed.
- **5-Day Daily Forecast**: Shows each upcoming day, weather icon, and daily max/min temperatures.
- **Celsius / Fahrenheit Toggle**: Instantly converts current and 5-day forecast temperatures between `°C` and `°F`.
- **Use My Location**: Uses the browser Geolocation API paired with a dedicated backend coordinates route.
- **Recent Searches**: Saves the last 5 searched cities in `localStorage` as clickable quick-search chips.
- **Error Handling & Logging**: Friendly backend JSON error messages, loading indicators, and server-side error logging.
- **Responsive Design**: Adapts cleanly between desktop and mobile screens.

## Tech Stack

- **Backend**: Python, Flask, Requests, Gunicorn (production WSGI server)
- **Frontend**: Plain HTML5, CSS3, Vanilla JavaScript (`fetch`, `localStorage`, Geolocation API)
- **Weather Data**: Open-Meteo Geocoding API & Open-Meteo Forecast API
- **Testing**: `pytest` with `unittest.mock`

## Screenshots

> _Add screenshots of your running app here before publishing._

| Desktop View | Mobile View |
| --- | --- |
| ![Desktop screenshot placeholder](docs/screenshot-desktop.png) | ![Mobile screenshot placeholder](docs/screenshot-mobile.png) |

## Project Structure

```text
weather-app/
├── app.py                  # Flask server, API routes, validation, and logging
├── templates/
│   └── index.html          # Main HTML template
├── static/
│   ├── style.css           # Responsive styles
│   └── script.js           # Client-side fetch, UI rendering, and localStorage
├── tests/
│   └── test_app.py         # Automated pytest suite with mocked API responses
├── requirements.txt        # Python dependencies
├── Procfile                # Gunicorn process command
├── render.yaml             # Render Blueprint configuration (free tier)
├── .gitignore              # Python, venv, cache, and editor ignores
└── README.md               # Project documentation
```

## Setup and Run Locally

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd weather-app
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell blocks `Activate.ps1`, run `.\venv\Scripts\python.exe` directly or use `venv\Scripts\activate.bat` in Command Prompt.)*

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the development server

```bash
python app.py
```

Open `http://127.0.0.1:5000/` in your browser.

## API Endpoints

### `GET /api/weather?city=<name>`

Looks up a city via Open-Meteo Geocoding and returns current weather plus a 5-day forecast.

**Example Request:**
```http
GET /api/weather?city=London
```

**Example Success Response (`200 OK`):**
```json
{
  "city": "London",
  "country": "United Kingdom",
  "current": {
    "temperature": 15.2,
    "humidity": 72,
    "wind_speed": 11.5,
    "weather_code": 63,
    "description": "Rain"
  },
  "daily": [
    {
      "date": "2026-12-12",
      "temp_max": 16.0,
      "temp_min": 9.0,
      "weather_code": 63,
      "description": "Rain"
    }
  ]
}
```

**Example Error Response (`400 Bad Request` / `404 Not Found`):**
```json
{
  "error": "City 'AtlantisXYZ' was not found."
}
```

---

### `GET /api/weather/coordinates?lat=<lat>&lon=<lon>`

Fetches current weather and a 5-day forecast directly from latitude (`-90` to `90`) and longitude (`-180` to `180`).

**Example Request:**
```http
GET /api/weather/coordinates?lat=35.6762&lon=139.6503
```

**Example Success Response (`200 OK`):**
```json
{
  "city": "Your Location",
  "country": "35.68°, 139.65°",
  "current": {
    "temperature": 21.4,
    "humidity": 60,
    "wind_speed": 8.0,
    "weather_code": 0,
    "description": "Clear sky"
  },
  "daily": [
    {
      "date": "2026-12-12",
      "temp_max": 22.0,
      "temp_min": 14.0,
      "weather_code": 0,
      "description": "Clear sky"
    }
  ]
}
```

## Running Tests

All backend tests mock Open-Meteo HTTP calls so they run quickly and offline:

```bash
pytest -v
```
*(Or on Windows without activating `venv`: `.\venv\Scripts\pytest.exe -v`)*

## Deployment (Render Free Tier)

This repository includes `requirements.txt` (with `gunicorn`), `Procfile`, and `render.yaml` ready for [Render](https://render.com/).

- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

## Future Improvements

- Reverse-geocode coordinates from **Use my location** into a city/neighborhood name.
- Display hourly temperature and precipitation charts for the current day.
- Add wind speed unit switching (`km/h` ↔ `mph`) alongside Celsius/Fahrenheit.
- Cache recent API responses briefly on the backend to reduce duplicate Open-Meteo requests.
