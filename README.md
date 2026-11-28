# alicees-weather

Hourly weather for a few Japanese cities, published on GitHub Pages as `weather.json` for the **Alice Theater** VRChat
world's bed panel (VRChat can only load strings from allow-listed hosts such as `*.github.io`).

- Source: [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0), no API key.
- `scripts/fetch_weather.py` writes `site/weather.json`; `.github/workflows/weather.yml` runs it every hour and deploys `site/` to Pages.
