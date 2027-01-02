"""
Per-User Saved Trips Storage Module for BudgetSafar.
Syllabus-friendly: uses built-in json, os, datetime, and try/except (Unit 6 File Handling).
Saves each logged-in user's favorite outing packages inside saved_trips.json.
"""

import json
import os
import secrets
from datetime import datetime, time as dtime

from models import FreeStop, Friend, Stop, TripPlan

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVED_TRIPS_FILE = os.path.join(BASE_DIR, "saved_trips.json")


def _load_all() -> dict:
    if not os.path.exists(SAVED_TRIPS_FILE):
        return {}
    try:
        with open(SAVED_TRIPS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_all(data: dict) -> None:
    with open(SAVED_TRIPS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_user_trips(username: str) -> list:
    """Returns list of saved trips for the given username (newest first)."""
    all_data = _load_all()
    trips = all_data.get(username.strip().lower(), [])
    return list(reversed(trips))


def save_user_trip(
    username: str,
    city: str,
    vibe_title: str,
    trip_date: str,
    start_time_obj,
    plan: TripPlan,
    friends: list,
    group_budget: int,
    label: str = "",
) -> dict:
    """Saves a TripPlan snapshot under the logged-in user's account."""
    key = username.strip().lower()
    all_data = _load_all()
    all_data.setdefault(key, [])

    entry = {
        "id": secrets.token_hex(4),
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "label": label or f"{city} — {vibe_title}",
        "city": city,
        "vibe_title": vibe_title,
        "trip_date": str(trip_date),
        "start_time": start_time_obj.strftime("%H:%M") if start_time_obj else "10:00",
        "group_budget": int(group_budget),
        "activity_cost": int(plan.activity_cost),
        "travel_cost": int(plan.travel_cost),
        "travel_time_mins": int(plan.travel_time_mins),
        "total_cost": int(plan.total_cost),
        "total_time_hrs": float(plan.total_time_hrs),
        "score": int(plan.score),
        "discount_saved": int(plan.discount_saved),
        "happiness_pct": int(plan.happiness_pct),
        "travel_legs": [int(x) for x in plan.travel_legs],
        "stops": [
            {
                "stop_id": s.stop_id,
                "name": s.name,
                "cost": s.cost,
                "eff_cost": int(eff),
                "duration_hrs": s.duration_hrs,
                "time_slot": s.time_slot,
                "category": s.category,
                "emoji": s.emoji,
                "rating": s.rating,
                "vibe": s.vibe,
                "is_free": isinstance(s, FreeStop) or s.cost == 0,
            }
            for s, eff in zip(plan.stops, plan.per_stop_costs)
        ],
        "friends": [
            {
                "name": f.name,
                "max_budget": int(f.max_budget),
                "free_slots": list(f.free_slots),
                "must_do_stops": list(f.must_do_stops),
            }
            for f in friends
        ],
        "friend_matches": [
            [fname, list(matched), list(missed)]
            for fname, matched, missed in plan.friend_matches
        ],
    }

    all_data[key].append(entry)
    _save_all(all_data)
    return entry


def delete_user_trip(username: str, trip_id: str) -> bool:
    """Deletes a saved trip by ID for the given user."""
    key = username.strip().lower()
    all_data = _load_all()
    trips = all_data.get(key, [])
    new_trips = [t for t in trips if t.get("id") != trip_id]
    if len(new_trips) == len(trips):
        return False
    all_data[key] = new_trips
    _save_all(all_data)
    return True


def rebuild_trip_for_pdf(entry: dict) -> tuple:
    """Rebuilds (TripPlan, friends_list, start_time_obj) from a saved trip dict."""
    stops = []
    per_stop_costs = []
    for sd in entry.get("stops", []):
        if sd.get("is_free"):
            s = FreeStop(
                sd["stop_id"], sd["name"], sd["duration_hrs"], sd["time_slot"],
                category=sd["category"], emoji=sd.get("emoji", "🌿"),
                rating=sd.get("rating", 4.5), vibe=sd.get("vibe", ""),
            )
        else:
            s = Stop(
                sd["stop_id"], sd["name"], sd["cost"], sd["duration_hrs"], sd["time_slot"],
                category=sd["category"], emoji=sd.get("emoji", "📍"),
                rating=sd.get("rating", 4.4), vibe=sd.get("vibe", ""),
            )
        stops.append(s)
        per_stop_costs.append(sd.get("eff_cost", s.cost))

    friends = [
        Friend(fd["name"], fd["max_budget"], fd["free_slots"], fd["must_do_stops"])
        for fd in entry.get("friends", [])
    ]
    friend_matches = [tuple(m) for m in entry.get("friend_matches", [])]

    plan = TripPlan(
        stops=stops,
        per_stop_costs=per_stop_costs,
        travel_legs=entry.get("travel_legs", []),
        activity_cost=entry.get("activity_cost", 0),
        travel_cost=entry.get("travel_cost", 0),
        travel_time_mins=entry.get("travel_time_mins", 0),
        total_time_hrs=entry.get("total_time_hrs", 0.0),
        score=entry.get("score", 0),
        discount_saved=entry.get("discount_saved", 0),
        friend_matches=friend_matches,
        happiness_pct=entry.get("happiness_pct", 100),
    )

    hh, mm = 10, 0
    raw_t = entry.get("start_time", "10:00")
    if isinstance(raw_t, str) and ":" in raw_t:
        parts = raw_t.split(":")
        hh, mm = int(parts[0]), int(parts[1])
    return plan, friends, dtime(hh, mm)
