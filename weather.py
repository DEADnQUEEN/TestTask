import json
import os
import sys
from typing import Optional

import requests
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.getenv("API_KEY")


with open("weather_codes.json", 'r', encoding="utf-8") as codes_file:
    WEATHER_CODES = {
        int(code): description
        for code, description in json.load(codes_file).items()
    }


def get_from_api(url) -> Optional[dict]:
    response = requests.get(url)

    json_dict = response.json()
    if response.status_code != requests.codes.ok:
        message = json_dict.get("reason", "")
        raise Exception(f"Ошибка полученния данных с API сервиса, статус ошибки {response.status_code}. Ответ описания от сервиса: \"{message}\"")

    return json_dict


def get_lat_lon_for_city(city: str) -> tuple[Optional[float], Optional[float]]:
    city_json = get_from_api(f"https://customer-geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json&apikey={API_KEY}")
    if city_json is None:
        return None, None

    results = city_json.get("results", [])
    if not results:
        raise Exception(f"Город не найден сервисом")

    city_result = results[0]
    if city_result.get("name").lower() != city.lower():
        raise Exception(f"Город не найден сервисом")

    return city_result.get("latitude"), city_result.get("longitude")


def show_current_weather(latitude: float, longitude: float):
    weather_response = get_from_api(f"https://customer-api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,weather_code&apikey={API_KEY}")

    temperature = round(weather_response.get('current', {}).get('temperature_2m', 0.0))
    temperature_unit = weather_response.get('current_units', {}).get('temperature_2m', "")

    weather_code = weather_response.get('current', {}).get("weather_code", -1)
    weather_description = WEATHER_CODES.get(weather_code, "")

    print(f"Температура: {temperature}{temperature_unit} | {weather_description}")


def main():
    args = sys.argv
    if len(args) < 2:
        print("Не указан город, проверьте правильность команды для запуска: python3 weather.py <city_name>")
        return

    city = args[1]

    lat, lon = get_lat_lon_for_city(city)
    if lat is None or lon is None:
        return

    show_current_weather(lat, lon)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(e)
