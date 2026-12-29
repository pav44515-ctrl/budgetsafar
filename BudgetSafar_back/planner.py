import random
from itertools import combinations
from data import build_travel_matrix, get_travel_time, get_travel_cost
from models import TripPlan

SLOT_ORDER = {"Morning": 0, "Afternoon": 1, "Evening": 2}

TRIP_VIBES = {
    "Balanced": {
        "emoji": "⚖️",
        "title": "Balanced Squad Day",
        "preferred_categories": [],
        "sort_mode": "Best Score",
    },
    "Foodie Trail": {
        "emoji": "🍕",
        "title": "Ultimate Foodie Trail",
        "preferred_categories": ["Food"],
        "sort_mode": "Best Score",
    },
    "Fun & Gaming": {
        "emoji": "🎮",
        "title": "Squad Arcade & Fun Day",
        "preferred_categories": ["Gaming", "Entertainment"],
        "sort_mode": "Best Score",
    },
    "Chill & Scenic": {
        "emoji": "🌿",
        "title": "Chill Sunset Hangout",
        "preferred_categories": ["Outdoors", "Culture"],
        "sort_mode": "Best Score",
    },
    "Ultra Saver": {
        "emoji": "💸",
        "title": "Pocket-Friendly Outing",
        "preferred_categories": [],
        "sort_mode": "Lowest Cost",
    },
}


def compute_squad_awards(friends: list) -> list:
    """Computes fun superlative badges for the squad based on their inputs."""
    if len(friends) < 2:
        return []
    big_spender = max(friends, key=lambda f: f.max_budget)
    smart_saver = min(friends, key=lambda f: f.max_budget)
    always_free = max(friends, key=lambda f: len(f.free_slots))
    picky_planner = max(friends, key=lambda f: len(f.must_do_stops))

    awards = [
        ("🤑", "Big Spender", big_spender.name, f"₹{big_spender.max_budget} budget"),
        ("🧠", "Smart Saver", smart_saver.name, f"₹{smart_saver.max_budget} cap"),
        ("🕒", "Always Free", always_free.name, f"{len(always_free.free_slots)}/3 slots"),
    ]
    if len(picky_planner.must_do_stops) > 0:
        awards.append(("🎯", "Vibe Curator", picky_planner.name, f"{len(picky_planner.must_do_stops)} must-dos"))
    return awards


def build_checklist(plan) -> list:
    """Builds a smart packing/prep checklist tailored to the stops in a plan."""
    items = ["📱 Phone + Charger / Power Bank", "💳 UPI / Small Cash Ready"]
    cats = {s.category for s in plan.stops}
    names = {s.name.lower() for s in plan.stops}

    if "Outdoors" in cats:
        items.extend(["💧 Water Bottle", "🕶️ Sunglasses / Cap"])
    if "Food" in cats:
        items.append("🧻 Wet Wipes / Tissues")
    if "Gaming" in cats:
        items.append("👟 Comfortable Shoes / Socks")
    if any("movie" in n for n in names):
        items.extend(["🎟️ Pre-book Movie Seats", "🧥 Light Jacket (AC hall)"])
    if "Culture" in cats:
        items.append("🪪 College / Photo ID Card")
    return list(dict.fromkeys(items))


def build_whatsapp_invite(plan, friends: list, trip_date: str, start_time_obj, vibe_title: str = "Squad Outing") -> str:
    """Generates a fun copy-paste WhatsApp / group chat invite message."""
    names_str = ", ".join(f.name for f in friends)
    schedule = plan.build_schedule(start_time_obj)
    stop_lines = []
    for i, item in enumerate(schedule, start=1):
        s = item["stop"]
        cost_txt = "FREE" if item["cost"] == 0 else f"₹{item['cost']}"
        stop_lines.append(f"  {i}. {item['start']} — {s.emoji} {s.name} ({cost_txt})")

    savings_line = f"\n🎉 Group discount saved ₹{plan.discount_saved}/person!" if plan.discount_saved > 0 else ""
    return (
        f"*{vibe_title}* 🧭✨\n"
        f"📅 Date: {trip_date} | 🕒 Starts: {start_time_obj.strftime('%I:%M %p')}\n"
        f"👥 Squad ({len(friends)}): {names_str}\n\n"
        f"*Itinerary:*\n" + "\n".join(stop_lines) + "\n\n"
        f"💸 Cost: *₹{plan.total_cost}/person* (Group total: ₹{plan.total_cost * len(friends)})\n"
        f"😊 Squad Match: *{plan.happiness_pct}%*{savings_line}\n"
        f"Reply IN if you're coming! 🚀"
    )


class TripConflictError(Exception):
    """Raised when no conflict-free outing plan can be generated, with smart suggestion."""

    def __init__(self, message: str, hint: str = ""):
        self.message = message
        self.hint = hint
        super().__init__(message)


def _find_best_partial_slot(friends: list) -> str:
    """Suggests the slot where the maximum number of friends are free."""
    slot_names = ["Morning", "Afternoon", "Evening"]
    counts = {}
    for slot in slot_names:
        free_people = [f.name for f in friends if slot in f.free_slots]
        counts[slot] = free_people

    best_slot = max(counts, key=lambda s: len(counts[s]))
    best_people = counts[best_slot]
    if not best_people:
        return "Select at least one free time slot for each friend."
    busy = [f.name for f in friends if f.name not in best_people]
    return (
        f"Best compromise: **{best_slot}** works for **{len(best_people)}/{len(friends)}** friends "
        f"({', '.join(best_people)}). Only **{', '.join(busy)}** would need to adjust!"
    )


def _compute_friend_matches(friends: list, combo_names: set) -> tuple:
    """Computes each friend's matched/missed must-dos and overall group happiness %."""
    matches = []
    total_must_dos = 0
    total_matched = 0
    for f in friends:
        matched = [name for name in f.must_do_stops if name in combo_names]
        missed = [name for name in f.must_do_stops if name not in combo_names]
        total_must_dos += len(f.must_do_stops)
        total_matched += len(matched)
        matches.append((f.name, matched, missed))

    if total_must_dos == 0:
        happiness = 100
    else:
        happiness = int(round((total_matched / total_must_dos) * 100))
    return matches, happiness


def generate_best_plans(
    friends: list,
    stops: list,
    max_stops: int = 3,
    top_n: int = 3,
    sort_by: str = "Best Score",
    selected_categories: list = None,
    group_discount: bool = True,
    rate_per_min: float = 1.0,
    vibe: str = "Balanced",
):
    """Generates top conflict-free plans ranked by chosen priority."""
    if not friends:
        raise TripConflictError("Please add at least one friend.")

    group_size = len(friends)
    group_budget = min(f.max_budget for f in friends)

    # 1. Common free slots via set intersection (&)
    common_slots = set(friends[0].free_slots)
    for f in friends[1:]:
        common_slots = common_slots & set(f.free_slots)

    if not common_slots:
        hint = _find_best_partial_slot(friends)
        raise TripConflictError("No common free time slot found for all friends!", hint=hint)

    ordered_slots = [s for s in ("Morning", "Afternoon", "Evening") if s in common_slots]

    # 2. Filter stops by common slots and optional categories
    valid_stops = [
        s for s in stops
        if s.time_slot in common_slots
        and (not selected_categories or s.category in selected_categories)
    ]
    if not valid_stops:
        raise TripConflictError(
            "No outing spots match your free slots and category filter.",
            hint="Try enabling more categories or time slots.",
        )

    # 3. Count must-do votes
    must_do_counts = {}
    for f in friends:
        for stop_name in f.must_do_stops:
            must_do_counts[stop_name] = must_do_counts.get(stop_name, 0) + 1

    matrix = build_travel_matrix(stops)
    possible_plans = []

    for r in range(1, min(max_stops, len(valid_stops)) + 1):
        for combo in combinations(valid_stops, r):
            # Sort combo chronologically: Morning -> Afternoon -> Evening
            ordered_combo = sorted(combo, key=lambda s: (SLOT_ORDER.get(s.time_slot, 9), s.stop_id))

            per_stop_costs = [
                s.get_cost(group_size=group_size, apply_discount=group_discount)
                for s in ordered_combo
            ]
            base_activity_cost = sum(s.cost for s in ordered_combo)
            activity_cost = sum(per_stop_costs)
            discount_saved = max(0, base_activity_cost - activity_cost)
            activity_time = sum(s.duration_hrs for s in ordered_combo)

            travel_legs = []
            travel_cost = 0
            travel_time_mins = 0
            for i in range(len(ordered_combo) - 1):
                mins = get_travel_time(ordered_combo[i].stop_id, ordered_combo[i + 1].stop_id, matrix=matrix)
                travel_legs.append(mins)
                travel_time_mins += mins
                travel_cost += get_travel_cost(
                    ordered_combo[i].stop_id,
                    ordered_combo[i + 1].stop_id,
                    rate_per_min=rate_per_min,
                    matrix=matrix,
                )

            total_cost = activity_cost + travel_cost
            total_time_hrs = round(activity_time + (travel_time_mins / 60), 1)

            if total_cost <= group_budget:
                combo_names = {s.name for s in ordered_combo}
                matches, happiness = _compute_friend_matches(friends, combo_names)

                vibe_cfg = TRIP_VIBES.get(vibe, TRIP_VIBES["Balanced"])
                preferred_cats = set(vibe_cfg["preferred_categories"])
                vibe_bonus = sum(14 for s in ordered_combo if s.category in preferred_cats)
                if vibe == "Ultra Saver":
                    vibe_bonus += sum(10 for s in ordered_combo if s.cost == 0)

                vote_pts = sum(must_do_counts.get(s.name, 0) * 12 for s in ordered_combo)
                score = vote_pts + len(ordered_combo) * 2 + vibe_bonus

                possible_plans.append(
                    TripPlan(
                        stops=ordered_combo,
                        per_stop_costs=per_stop_costs,
                        travel_legs=travel_legs,
                        activity_cost=activity_cost,
                        travel_cost=travel_cost,
                        travel_time_mins=travel_time_mins,
                        total_time_hrs=total_time_hrs,
                        score=score,
                        discount_saved=discount_saved,
                        friend_matches=matches,
                        happiness_pct=happiness,
                    )
                )

    if not possible_plans:
        cheapest = min(s.get_cost(group_size=group_size, apply_discount=group_discount) for s in valid_stops)
        extra_needed = max(0, cheapest - group_budget)
        raise TripConflictError(
            f"No plan fits within the ₹{group_budget} group budget.",
            hint=f"Increasing the lowest budget by just **₹{extra_needed}** unlocks your first stop!" if extra_needed > 0 else "Try reducing Max Stops.",
        )

    effective_sort = sort_by
    if vibe == "Ultra Saver" and sort_by in ("Best Score", "Best Match"):
        effective_sort = "Lowest Cost"

    # 4. Sort plans using lambda based on chosen priority
    if effective_sort == "Lowest Cost":
        possible_plans.sort(key=lambda p: (p.total_cost, -p.happiness_pct, -p.score))
    elif effective_sort == "Shortest Time":
        possible_plans.sort(key=lambda p: (p.total_time_hrs, p.total_cost, -p.score))
    elif effective_sort == "Happiest Group":
        possible_plans.sort(key=lambda p: (-p.happiness_pct, -p.score, p.total_cost))
    else:  # Best Score
        possible_plans.sort(key=lambda p: (-p.score, -p.happiness_pct, p.total_cost))

    vibe_info = TRIP_VIBES.get(vibe, TRIP_VIBES["Balanced"])
    return {
        "plans": possible_plans[:top_n],
        "all_plans": possible_plans,
        "total_valid": len(possible_plans),
        "common_slots": ordered_slots,
        "must_do_counts": must_do_counts,
        "group_budget": group_budget,
        "vibe": vibe,
        "vibe_title": vibe_info["title"],
    }


def pick_surprise_plan(all_plans: list):
    """Returns a random fun plan from the valid combinations."""
    if not all_plans:
        return None
    pool = all_plans[: min(len(all_plans), 15)]
    return random.choice(pool)
