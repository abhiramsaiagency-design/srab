#!/usr/bin/env python3
"""
Business Phone Number Scraper
Finds local businesses WITHOUT websites using Google Maps Places API.
"""

import os
import csv
import time
import click
import requests
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich import print as rprint

load_dotenv()
console = Console()

BUSINESS_TYPES = [
    "dental", "dentist", "doctor", "clinic", "hospital",
    "hotel", "motel", "restaurant", "cafe", "bar",
    "gym", "salon", "barber", "spa", "nail salon",
    "plumber", "electrician", "lawyer", "accountant",
    "pharmacy", "grocery", "bakery", "florist",
    "auto repair", "car wash", "real estate",
    "insurance", "school", "church", "vet",
]

GOOGLE_PLACES_TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
GOOGLE_PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


def search_places(api_key: str, query: str, location: str, page_token: str = None) -> dict:
    params = {
        "query": f"{query} in {location}",
        "key": api_key,
        "type": "establishment",
    }
    if page_token:
        params = {"pagetoken": page_token, "key": api_key}
        time.sleep(2)  # Google requires a short delay before using page tokens

    resp = requests.get(GOOGLE_PLACES_TEXT_SEARCH_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_place_details(api_key: str, place_id: str) -> dict:
    params = {
        "place_id": place_id,
        "fields": "name,formatted_phone_number,website,formatted_address,rating,user_ratings_total,business_status",
        "key": api_key,
    }
    resp = requests.get(GOOGLE_PLACE_DETAILS_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json().get("result", {})


def save_to_csv(results: list, filename: str):
    if not results:
        return
    fieldnames = ["name", "phone", "address", "rating", "reviews", "status"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def display_results_table(results: list):
    if not results:
        console.print("[yellow]No results found.[/yellow]")
        return

    table = Table(title=f"Businesses Without Websites ({len(results)} found)", show_lines=True)
    table.add_column("#", style="dim", width=4)
    table.add_column("Business Name", style="bold cyan", min_width=25)
    table.add_column("Phone Number", style="bold green", min_width=16)
    table.add_column("Address", style="white", min_width=30)
    table.add_column("Rating", style="yellow", width=8)
    table.add_column("Reviews", style="dim", width=8)

    for i, biz in enumerate(results, 1):
        table.add_row(
            str(i),
            biz["name"],
            biz["phone"],
            biz["address"],
            str(biz["rating"]) if biz["rating"] else "N/A",
            str(biz["reviews"]) if biz["reviews"] else "N/A",
        )

    console.print(table)


@click.command()
@click.option("--api-key", envvar="GOOGLE_MAPS_API_KEY", help="Google Maps API key (or set GOOGLE_MAPS_API_KEY env var)")
@click.option("--business-type", "-b", prompt="Business type (e.g. dental, hotel, restaurant)", help="Type of business to search")
@click.option("--location", "-l", prompt="Location (e.g. Miami FL, New York, Chicago)", help="City/area to search in")
@click.option("--count", "-n", default=50, show_default=True, prompt="How many phone numbers to collect", type=int, help="Number of phone numbers to collect")
@click.option("--output", "-o", default=None, help="Output CSV filename (auto-generated if not set)")
@click.option("--no-save", is_flag=True, default=False, help="Do not save results to CSV")
def scrape(api_key, business_type, location, count, output, no_save):
    """
    Scrape phone numbers of local businesses WITHOUT websites from Google Maps.

    Example:\n
        python scraper.py --business-type dental --location "Miami FL" --count 50
    """

    if not api_key:
        console.print("[bold red]Error:[/bold red] Google Maps API key is required.")
        console.print("  Set it via: export GOOGLE_MAPS_API_KEY=your_key")
        console.print("  Or use: --api-key your_key")
        raise SystemExit(1)

    console.print(f"\n[bold]Business Phone Scraper[/bold]")
    console.print(f"  Business type : [cyan]{business_type}[/cyan]")
    console.print(f"  Location      : [cyan]{location}[/cyan]")
    console.print(f"  Target count  : [cyan]{count}[/cyan] phone numbers\n")

    results = []
    next_page_token = None
    place_ids_seen = set()
    api_calls = 0
    max_pages = 10  # Google returns max ~20 per page, so 10 pages = ~200 candidates

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console,
    ) as progress:
        task = progress.add_task(f"Searching for {count} numbers...", total=count)

        for page_num in range(max_pages):
            if len(results) >= count:
                break

            progress.update(task, description=f"Fetching search page {page_num + 1}...")

            try:
                search_data = search_places(api_key, business_type, location, next_page_token)
                api_calls += 1
            except requests.HTTPError as e:
                console.print(f"[red]Search request failed: {e}[/red]")
                break

            status = search_data.get("status")
            if status not in ("OK", "ZERO_RESULTS"):
                console.print(f"[red]Google API error: {status} - {search_data.get('error_message', '')}[/red]")
                break

            candidates = search_data.get("results", [])
            if not candidates:
                console.print("[yellow]No more results from Google.[/yellow]")
                break

            for place in candidates:
                if len(results) >= count:
                    break

                place_id = place.get("place_id")
                if not place_id or place_id in place_ids_seen:
                    continue
                place_ids_seen.add(place_id)

                progress.update(task, description=f"Checking: {place.get('name', '')[:35]}...")

                try:
                    details = get_place_details(api_key, place_id)
                    api_calls += 1
                except requests.HTTPError:
                    continue

                # Only include businesses WITHOUT a website
                if details.get("website"):
                    continue

                phone = details.get("formatted_phone_number", "").strip()
                if not phone:
                    continue  # Skip if no phone number either

                business_status = details.get("business_status", "")
                if business_status == "CLOSED_PERMANENTLY":
                    continue

                results.append({
                    "name": details.get("name", place.get("name", "")),
                    "phone": phone,
                    "address": details.get("formatted_address", ""),
                    "rating": details.get("rating", ""),
                    "reviews": details.get("user_ratings_total", ""),
                    "status": business_status,
                })

                progress.advance(task)

            next_page_token = search_data.get("next_page_token")
            if not next_page_token:
                console.print("[dim]No more pages available from Google.[/dim]")
                break

    console.print(f"\n[green]Done![/green] Found [bold]{len(results)}[/bold] businesses without websites. (API calls made: {api_calls})\n")

    display_results_table(results)

    if not no_save and results:
        if not output:
            safe_biz = business_type.replace(" ", "_")
            safe_loc = location.replace(" ", "_").replace(",", "")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output = f"{safe_biz}_{safe_loc}_{timestamp}.csv"

        save_to_csv(results, output)
        console.print(f"\n[bold green]Saved to:[/bold green] {output}")


if __name__ == "__main__":
    scrape()
