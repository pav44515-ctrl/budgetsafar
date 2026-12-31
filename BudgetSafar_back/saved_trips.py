"""
Per-User Saved Trips Storage Module for BudgetSafar.
Primary storage: XAMPP MySQL (`saved_trips`, `saved_trip_stops`, `saved_trip_friends`).
Fallback storage: local `saved_trips.json` if MySQL/PyMySQL is not currently reachable.
"""

import json
import os
import secrets
from datetime import datetime, time as dtime

from data import db_cursor, is_db_available
from models import FreeStop, Friend, Stop, TripPlan

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVED_TRIPS_FILE = os.path.join(BASE_DIR, "saved_trips.json")


def _load_all_json() -> dict:
    if not os.path.exists(SAVED_TRIPS_FILE):
        return {}
    try:
        with open(SAVED_TRIPS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_all_json(data: dict) -> None:
    with open(SAVED_TRIPS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_user_trips(username: str) -> list:
    """Returns list of saved trips for the given username (newest first)."""
    key = username.strip().lower()

    if is_db_available():
        try:
            with db_cursor() as cur:
                cur.execute(
                    """
                    SELECT st.*
                    FROM saved_trips st
                    JOIN users u ON u.id = st.user_id
                    WHERE u.username = %s
                    ORDER BY st.saved_at DESC, st.id DESC
                    """,
                    (key,),
                )
                trip_rows = cur.fetchall()
                results = []
                for row in trip_rows:
                    cur.execute(
                        "SELECT * FROM saved_trip_stops WHERE trip_id = %s ORDER BY stop_order ASC",
                        (row["id"],),
                    )
                    stop_rows = cur.fetchall()
                    cur.execute(
                        "SELECT * FROM saved_trip_friends WHERE trip_id = %s ORDER BY id ASC",
                        (row["id"],),
                    )
                    friend_rows = cur.fetchall()

                    results.append(
                        {
                            "id": row["trip_code"],
                            "saved_at": row["saved_at"].strftime("%Y-%m-%d %H:%M") if row["saved_at"] else "",
                            "label": row["label"],
                            "city": row["city_name"],
                            "vibe_title": row["vibe_title"],
                            "trip_date": str(row["trip_date"]),
                            "start_time": row["start_time"],
                            "group_budget": int(row["group_budget"]),
                            "activity_cost": int(row["activity_cost"]),
                            "travel_cost": int(row["travel_cost"]),
                            "travel_time_mins": int(row["travel_time_mins"]),
                            "total_cost": int(row["total_cost"]),
                            "total_time_hrs": float(row["total_time_hrs"]),
                            "score": int(row["score"]),
                            "discount_saved": int(row["discount_saved"]),
                            "happiness_pct": int(row["happiness_pct"]),
                            "travel_legs": json.loads(row["travel_legs_json"] or "[]"),
                            "friend_matches": json.loads(row["friend_matches_json"] or "[]"),
                            "stops": [
                                {
                                    "stop_id": int(s["stop_num"]),
                                    "name": s["name"],
                                    "cost": int(s["cost"]),
                                    "eff_cost": int(s["eff_cost"]),
                                    "duration_hrs": float(s["duration_hrs"]),
                                    "time_slot": s["time_slot"],
                                    "category": s["category"],
                                    "emoji": s["emoji"],
                                    "rating": float(s["rating"]),
                                    "vibe": s["vibe"],
                                    "is_free": bool(s["is_free"]),
                                }
                                for s in stop_rows
                            ],
                            "friends": [
                                {
                                    "name": f["name"],
                                    "max_budget": int(f["max_budget"]),
                                    "free_slots": json.loads(f["free_slots_json"] or "[]"),
                                    "must_do_stops": json.loads(f["must_do_stops_json"] or "[]"),
                                }
                                for f in friend_rows
                            ],
                        }
                    )
                return results
        except Exception:
            pass

    all_data = _load_all_json()
    trips = all_data.get(key, [])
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
    source_app: str = "backend",
) -> dict:
    """Saves a TripPlan snapshot under the logged-in user's account."""
    key = username.strip().lower()
    trip_code = secrets.token_hex(4)
    start_str = start_time_obj.strftime("%H:%M") if start_time_obj else "10:00"
    final_label = label or f"{city} — {vibe_title}"

    stops_payload = [
        {
            "stop_id": s.stop_id,
            "name": s.name,
            "cost": int(s.cost),
            "eff_cost": int(eff),
            "duration_hrs": float(s.duration_hrs),
            "time_slot": s.time_slot,
            "category": s.category,
            "emoji": s.emoji,
            "rating": float(s.rating),
            "vibe": s.vibe,
            "is_free": isinstance(s, FreeStop) or s.cost == 0,
        }
        for s, eff in zip(plan.stops, plan.per_stop_costs)
    ]
    friends_payload = [
        {
            "name": f.name,
            "max_budget": int(f.max_budget),
            "free_slots": list(f.free_slots),
            "must_do_stops": list(f.must_do_stops),
        }
        for f in friends
    ]
    matches_payload = [
        [fname, list(matched), list(missed)]
        for fname, matched, missed in plan.friend_matches
    ]

    entry = {
        "id": trip_code,
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "label": final_label,
        "city": city,
        "vibe_title": vibe_title,
        "trip_date": str(trip_date),
        "start_time": start_str,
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
        "stops": stops_payload,
        "friends": friends_payload,
        "friend_matches": matches_payload,
    }

    if is_db_available():
        try:
            with db_cursor(commit=True) as cur:
                cur.execute("SELECT id FROM users WHERE username = %s", (key,))
                user_row = cur.fetchone()
                if not user_row:
                    raise RuntimeError(f"User '{key}' not found in MySQL users table.")
                cur.execute("SELECT id FROM cities WHERE name = %s", (city,))
                city_row = cur.fetchone()
                city_id = city_row["id"] if city_row else None

                cur.execute(
                    """
                    INSERT INTO saved_trips (
                        trip_code, user_id, city_id, city_name, label, vibe_title,
                        trip_date, start_time, group_budget, activity_cost, travel_cost,
                        travel_time_mins, total_cost, total_time_hrs, score,
                        discount_saved, happiness_pct, travel_legs_json,
                        friend_matches_json, source_app
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s, %s
                    )
                    """,
                    (
                        trip_code,
                        user_row["id"],
                        city_id,
                        city,
                        final_label,
                        vibe_title,
                        str(trip_date),
                        start_str,
                        int(group_budget),
                        int(plan.activity_cost),
                        int(plan.travel_cost),
                        int(plan.travel_time_mins),
                        int(plan.total_cost),
                        float(plan.total_time_hrs),
                        int(plan.score),
                        int(plan.discount_saved),
                        int(plan.happiness_pct),
                        json.dumps(entry["travel_legs"]),
                        json.dumps(matches_payload),
                        source_app if source_app in ("backend", "frontend") else "backend",
                    ),
                )
                trip_id = cur.lastrowid

                for idx, s in enumerate(stops_payload):
                    cur.execute(
                        """
                        INSERT INTO saved_trip_stops (
                            trip_id, stop_order, stop_num, name, cost, eff_cost,
                            duration_hrs, time_slot, category, emoji, rating, vibe, is_free
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            trip_id,
                            idx,
                            int(s["stop_id"]),
                            s["name"],
                            s["cost"],
                            s["eff_cost"],
                            s["duration_hrs"],
                            s["time_slot"],
                            s["category"],
                            s["emoji"],
                            s["rating"],
                            s["vibe"],
                            1 if s["is_free"] else 0,
                        ),
                    )

                for f in friends_payload:
                    cur.execute(
                        """
                        INSERT INTO saved_trip_friends (
                            trip_id, name, max_budget, free_slots_json, must_do_stops_json
                        ) VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            trip_id,
                            f["name"],
                            f["max_budget"],
                            json.dumps(f["free_slots"]),
                            json.dumps(f["must_do_stops"]),
                        ),
                    )
            return entry
        except Exception:
            pass

    all_data = _load_all_json()
    all_data.setdefault(key, []).append(entry)
    _save_all_json(all_data)
    return entry


def delete_user_trip(username: str, trip_id: str) -> bool:
    """Deletes a saved trip by trip_code for the given user."""
    key = username.strip().lower()

    if is_db_available():
        try:
            with db_cursor(commit=True) as cur:
                cur.execute(
                    """
                    DELETE st FROM saved_trips st
                    JOIN users u ON u.id = st.user_id
                    WHERE u.username = %s AND st.trip_code = %s
                    """,
                    (key, trip_id),
                )
                return cur.rowcount > 0
        except Exception:
            pass

    all_data = _load_all_json()
    trips = all_data.get(key, [])
    new_trips = [t for t in trips if t.get("id") != trip_id]
    if len(new_trips) == len(trips):
        return False
    all_data[key] = new_trips
    _save_all_json(all_data)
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


def save_trip_payload_from_api(username: str, label: str, plan: dict, meta: dict) -> dict:
    """Saves a frontend JS trip payload directly into MySQL using the same normalized tables."""
    stops = []
    per_stop_costs = []
    eff_list = plan.get("perStopCosts", [])
    for idx, sd in enumerate(plan.get("stops", [])):
        cost = int(sd.get("cost", 0))
        if cost == 0:
            s = FreeStop(
                int(sd.get("id", idx)), sd.get("name", "Spot"), float(sd.get("durationHrs", 1.5)),
                sd.get("slot", "Morning"), category=sd.get("category", "Outdoors"),
                emoji=sd.get("emoji", "🌿"), rating=float(sd.get("rating", 4.5)),
                vibe=sd.get("vibe", ""),
            )
        else:
            s = Stop(
                int(sd.get("id", idx)), sd.get("name", "Spot"), cost, float(sd.get("durationHrs", 1.5)),
                sd.get("slot", "Morning"), category=sd.get("category", "Fun"),
                emoji=sd.get("emoji", "📍"), rating=float(sd.get("rating", 4.5)),
                vibe=sd.get("vibe", ""),
            )
        stops.append(s)
        per_stop_costs.append(int(eff_list[idx]) if idx < len(eff_list) else cost)

    friends = [
        Friend(fd.get("name", "Friend"), int(fd.get("budget", 0)), fd.get("slots", []), fd.get("mustDo", []))
        for fd in meta.get("friends", [])
    ]
    matches = [
        (m.get("name", ""), m.get("matched", []), m.get("missed", [])) if isinstance(m, dict) else tuple(m)
        for m in plan.get("friendMatches", [])
    ]
    trip_obj = TripPlan(
        stops=stops,
        per_stop_costs=per_stop_costs,
        travel_legs=[int(x) for x in plan.get("travelLegs", [])],
        activity_cost=int(plan.get("activityCost", 0)),
        travel_cost=int(plan.get("travelCost", 0)),
        travel_time_mins=int(plan.get("travelMins", 0)),
        total_time_hrs=float(plan.get("totalTimeHrs", 0.0)),
        score=int(plan.get("score", 0)),
        discount_saved=int(plan.get("discountSaved", 0)),
        friend_matches=matches,
        happiness_pct=int(plan.get("happinessPct", 100)),
    )

    hh, mm = 10, 0
    raw_t = meta.get("startTime", "10:00")
    if isinstance(raw_t, str) and ":" in raw_t:
        parts = raw_t.split(":")
        hh, mm = int(parts[0]), int(parts[1])

    return save_user_trip(
        username=username,
        city=meta.get("city", "Ahmedabad"),
        vibe_title=meta.get("vibeTitle", "Balanced Squad Day"),
        trip_date=str(meta.get("tripDate", "")),
        start_time_obj=dtime(hh, mm),
        plan=trip_obj,
        friends=friends,
        group_budget=int(meta.get("groupBudget", 0)),
        label=label,
        source_app="frontend",
    )


def format_trips_for_frontend(entries: list) -> list:
    """Converts saved trips from get_user_trips() into the frontend JS JSON shape."""
    out = []
    for e in entries:
        out.append({
            "id": e["id"],
            "label": e["label"],
            "savedAt": e["saved_at"],
            "plan": {
                "stops": [
                    {
                        "id": s["stop_id"],
                        "name": s["name"],
                        "cost": s["cost"],
                        "durationHrs": s["duration_hrs"],
                        "slot": s["time_slot"],
                        "category": s["category"],
                        "emoji": s["emoji"],
                        "vibe": s["vibe"],
                    }
                    for s in e.get("stops", [])
                ],
                "perStopCosts": [s["eff_cost"] for s in e.get("stops", [])],
                "travelLegs": e.get("travel_legs", []),
                "activityCost": e["activity_cost"],
                "travelCost": e["travel_cost"],
                "travelMins": e["travel_time_mins"],
                "totalCost": e["total_cost"],
                "totalTimeHrs": e["total_time_hrs"],
                "score": e["score"],
                "discountSaved": e["discount_saved"],
                "happinessPct": e["happiness_pct"],
                "friendMatches": [
                    {"name": m[0], "matched": m[1], "missed": m[2]} if isinstance(m, (list, tuple)) and len(m) >= 3 else m
                    for m in e.get("friend_matches", [])
                ],
            },
            "meta": {
                "city": e["city"],
                "vibeTitle": e["vibe_title"],
                "tripDate": e["trip_date"],
                "startTime": e["start_time"],
                "groupBudget": e["group_budget"],
                "friends": [
                    {
                        "name": f["name"],
                        "budget": f["max_budget"],
                        "slots": f["free_slots"],
                        "mustDo": f["must_do_stops"],
                    }
                    for f in e.get("friends", [])
                ],
            },
        })
    return out
