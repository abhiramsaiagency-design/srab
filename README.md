# Business Phone Scraper

Find local businesses **without websites** and collect their phone numbers using Google Maps Places API.

## Features

- Select business type (dental, hotel, restaurant, etc.)
- Search by city/location
- Choose how many phone numbers to collect (up to 200)
- Filters out businesses that already have websites
- Live streaming results in the web UI
- Export results to CSV
- CLI and Web UI both available

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get a Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable **Places API**
3. Generate an API key

### 3. Configure your API key

```bash
cp .env.example .env
# Edit .env and paste your API key
```

---

## Option A — Web UI (recommended)

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

- Select business type from the dropdown
- Enter your location (e.g. `Miami FL`)
- Drag the slider to choose how many numbers (e.g. 50)
- Click **Start Scraping** — results stream live
- Click **Download CSV** when done

---

## Option B — Command Line

```bash
python scraper.py \
  --business-type "dental" \
  --location "Miami FL" \
  --count 50
```

### CLI Options

| Option | Description |
|--------|-------------|
| `--business-type` / `-b` | Type of business (dental, hotel, etc.) |
| `--location` / `-l` | City or area to search |
| `--count` / `-n` | How many phone numbers to collect (default: 50) |
| `--output` / `-o` | Output CSV filename (auto-generated if not set) |
| `--api-key` | Google Maps API key (or use .env) |
| `--no-save` | Print results only, don't save CSV |

### Examples

```bash
# Find 50 dental offices in Miami without websites
python scraper.py -b dental -l "Miami FL" -n 50

# Find 30 hotels in New York
python scraper.py -b hotel -l "New York" -n 30

# Find 100 restaurants in Chicago, save to custom file
python scraper.py -b restaurant -l "Chicago IL" -n 100 -o chicago_restaurants.csv
```

---

## Output

Results are saved as CSV with columns:
- `name` — Business name
- `phone` — Phone number
- `address` — Full address
- `rating` — Google rating (if available)
- `reviews` — Number of reviews

## Notes

- Google Places API has usage limits and costs. Check [pricing](https://developers.google.com/maps/documentation/places/web-service/usage-and-billing).
- Each business requires 2 API calls (search + details). Plan accordingly.
- Results are capped at 200 per search to stay within reasonable API usage.
