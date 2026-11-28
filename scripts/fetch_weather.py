"""Fetch the weather for a few Japanese cities from Open-Meteo (https://open-meteo.com, CC BY 4.0) and write
site/weather.json for the Alice Theater VRChat world (read there with VRCStringDownloader from GitHub Pages).

Output (compact, for Udon's VRCJson):
{"updated": "2026-11-28T18:00", "source": "Open-Meteo.com",
 "cities": [{"id": "tokyo", "name": "東京", "now": {"t": 12.3, "code": 3, "day": 1},
             "days": [{"date": "2026-11-28", "code": 61, "max": 14.1, "min": 7.0, "pop": 60}, {...tomorrow}]}, ...]}
"code" is the WMO weather code Open-Meteo uses (0 clear, 1-3 cloudy, 45/48 fog, 51-67 rain, 71-77 snow, 80-82 showers,
85-86 snow showers, 95-99 thunder)."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

CITIES = [("sapporo", "札幌", 43.0618, 141.3545), ("sendai", "仙台", 38.2682, 140.8694), ("tokyo", "東京", 35.6895, 139.6917),
          ("nagoya", "名古屋", 35.1815, 136.9066), ("osaka", "大阪", 34.6937, 135.5023), ("hiroshima", "広島", 34.3853, 132.4553),
          ("fukuoka", "福岡", 33.5904, 130.4017), ("naha", "那覇", 26.2124, 127.6809)]

def main(out_dir):
    q = {"latitude": ",".join(str(c[2]) for c in CITIES), "longitude": ",".join(str(c[3]) for c in CITIES),
         "current": "temperature_2m,weather_code,is_day",
         "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
         "timezone": "Asia/Tokyo", "forecast_days": 2}
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "alicees-weather (GitHub Actions)"})
    for attempt in range(5):   # Open-Meteo sometimes times out on the TLS handshake from the runners: retry with a backoff
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            break
        except (urllib.error.URLError, TimeoutError) as e:
            print("attempt", attempt + 1, "failed:", e)
            if attempt == 4: raise
            time.sleep(15 * (attempt + 1))
    if isinstance(data, dict): data = [data]
    cities = []
    for (cid, name, _, _), d in zip(CITIES, data):
        cur, day = d["current"], d["daily"]
        days = [{"date": day["time"][i], "code": day["weather_code"][i], "max": day["temperature_2m_max"][i],
                 "min": day["temperature_2m_min"][i], "pop": day["precipitation_probability_max"][i]} for i in range(len(day["time"]))]
        cities.append({"id": cid, "name": name, "now": {"t": cur["temperature_2m"], "code": cur["weather_code"], "day": cur["is_day"]},
                       "days": days})
    doc = {"updated": data[0]["current"]["time"], "source": "Open-Meteo.com", "cities": cities}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "weather.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write('<!doctype html><meta charset="utf-8"><title>alicees-weather</title>'
                '<p>Weather data for the Alice Theater VRChat world: <a href="weather.json">weather.json</a>. '
                'Weather data by <a href="https://open-meteo.com/">Open-Meteo.com</a> (CC BY 4.0).</p>')
    print("wrote", len(cities), "cities, updated", doc["updated"])

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "site")
