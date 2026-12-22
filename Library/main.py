
from flask import Flask, render_template, request
import requests

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():

    weather = None
    error = None

    if request.method == "POST":

        city = request.form.get("city", "").strip()

        if not city:
            error = "Please enter a city name."

        else:
            try:
                # Find city coordinates
                geo_url = "https://geocoding-api.open-meteo.com/v1/search"

                geo_response = requests.get(
                    geo_url,
                    params={
                        "name": city,
                        "count": 1,
                        "language": "en"
                    },
                    timeout=10
                )

                geo_response.raise_for_status()
                geo_data = geo_response.json()

                if not geo_data.get("results"):
                    error = "City not found."

                else:
                    location = geo_data["results"][0]

                    # Get weather information
                    weather_url = "https://api.open-meteo.com/v1/forecast"

                    weather_response = requests.get(
                        weather_url,
                        params={
                            "latitude": location["latitude"],
                            "longitude": location["longitude"],
                            "current": (
                                "temperature_2m,"
                                "relative_humidity_2m,"
                                "wind_speed_10m,"
                                "weather_code"
                            )
                        },
                        timeout=10
                    )

                    weather_response.raise_for_status()

                    current = weather_response.json()["current"]

                    weather = {
                        "city": location["name"],
                        "country": location.get("country", ""),
                        "temperature": current["temperature_2m"],
                        "humidity": current["relative_humidity_2m"],
                        "wind": current["wind_speed_10m"],
                        "code": current["weather_code"]
                    }

            except requests.exceptions.RequestException:
                error = "Connection error. Please try again."

            except (KeyError, IndexError, ValueError):
                error = "Could not retrieve weather information."

    return render_template(
        "index.html",
        weather=weather,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
