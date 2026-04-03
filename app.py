#!/usr/bin/env python3
"""
Flask Web UI for Business Phone Number Scraper
"""

import os
import csv
import io
import time
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
CORS(app)

BUSINESS_TYPES = [
    "Dental / Dentist",
    "Doctor / Clinic",
    "Hospital",
    "Hotel",
    "Motel",
    "Restaurant",
    "Cafe / Coffee Shop",
    "Bar / Pub",
    "Gym / Fitness Center",
    "Hair Salon",
    "Barber Shop",
    "Spa",
    "Nail Salon",
    "Plumber",
    "Electrician",
    "Lawyer / Attorney",
    "Accountant / CPA",
    "Pharmacy",
    "Grocery Store",
    "Bakery",
    "Florist",
    "Auto Repair",
    "Car Wash",
    "Real Estate Agent",
    "Insurance Agency",
    "School / Tutoring",
    "Church / Place of Worship",
    "Veterinarian",
    "Landscaping",
    "Cleaning Service",
    "Pest Control",
    "Roofing",
    "Painting",
    "Locksmith",
    "Moving Company",
]

GOOGLE_PLACES_TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
GOOGLE_PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


def search_places(api_key, query, location, page_token=None):
    if page_token:
        params = {"pagetoken": page_token, "key": api_key}
        time.sleep(2)
    else:
        params = {
            "query": f"{query} in {location}",
            "key": api_key,
            "type": "establishment",
        }
    resp = requests.get(GOOGLE_PLACES_TEXT_SEARCH_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_place_details(api_key, place_id):
    params = {
        "place_id": place_id,
        "fields": "name,formatted_phone_number,website,formatted_address,rating,user_ratings_total,business_status",
        "key": api_key,
    }
    resp = requests.get(GOOGLE_PLACE_DETAILS_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json().get("result", {})


@app.route("/")
def index():
    return render_template("index.html", business_types=BUSINESS_TYPES)


@app.route("/scrape-stream")
def scrape_stream():
    """Server-Sent Events endpoint — streams results as they are found."""
    api_key = request.args.get("api_key") or os.getenv("GOOGLE_MAPS_API_KEY", "")
    business_type = request.args.get("business_type", "")
    location = request.args.get("location", "")
    count = min(int(request.args.get("count", 50)), 200)  # cap at 200

    def generate():
        if not api_key:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Missing Google Maps API key'})}\n\n"
            return
        if not business_type or not location:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Business type and location are required'})}\n\n"
            return

        results = []
        next_page_token = None
        place_ids_seen = set()

        yield f"data: {json.dumps({'type': 'status', 'message': f'Searching for {business_type} in {location}...'})}\n\n"

        for page_num in range(10):
            if len(results) >= count:
                break

            try:
                search_data = search_places(api_key, business_type, location, next_page_token)
            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'message': f'Search failed: {str(e)}'})}\n\n"
                break

            status = search_data.get("status")
            if status not in ("OK", "ZERO_RESULTS"):
                msg = search_data.get("error_message", status)
                yield f"data: {json.dumps({'type': 'error', 'message': f'Google API error: {msg}'})}\n\n"
                break

            candidates = search_data.get("results", [])
            if not candidates:
                yield f"data: {json.dumps({'type': 'status', 'message': 'No more results from Google.'})}\n\n"
                break

            for place in candidates:
                if len(results) >= count:
                    break

                place_id = place.get("place_id")
                if not place_id or place_id in place_ids_seen:
                    continue
                place_ids_seen.add(place_id)

                name = place.get("name", "")
                yield f"data: {json.dumps({'type': 'checking', 'message': f'Checking: {name}'})}\n\n"

                try:
                    details = get_place_details(api_key, place_id)
                except Exception:
                    continue

                if details.get("website"):
                    continue

                phone = details.get("formatted_phone_number", "").strip()
                if not phone:
                    continue

                if details.get("business_status") == "CLOSED_PERMANENTLY":
                    continue

                result = {
                    "name": details.get("name", name),
                    "phone": phone,
                    "address": details.get("formatted_address", ""),
                    "rating": details.get("rating", ""),
                    "reviews": details.get("user_ratings_total", ""),
                }
                results.append(result)

                yield f"data: {json.dumps({'type': 'result', 'data': result, 'count': len(results), 'total': count})}\n\n"

            next_page_token = search_data.get("next_page_token")
            if not next_page_token:
                break

        yield f"data: {json.dumps({'type': 'done', 'total_found': len(results)})}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.route("/download-csv", methods=["POST"])
def download_csv():
    data = request.get_json()
    results = data.get("results", [])
    business_type = data.get("business_type", "businesses")
    location = data.get("location", "")

    si = io.StringIO()
    writer = csv.DictWriter(si, fieldnames=["name", "phone", "address", "rating", "reviews"])
    writer.writeheader()
    writer.writerows(results)

    safe_biz = business_type.replace(" ", "_").replace("/", "-")
    safe_loc = location.replace(" ", "_").replace(",", "")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_biz}_{safe_loc}_{timestamp}.csv"

    return Response(
        si.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    print(f"\nBusiness Phone Scraper running at: http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=debug)
