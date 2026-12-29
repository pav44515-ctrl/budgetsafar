from datetime import datetime, time as dtime, timedelta

# Realistic earliest clock start per time slot
SLOT_MIN_START = {
    "Morning": dtime(9, 0),
    "Afternoon": dtime(12, 30),
    "Evening": dtime(17, 0),
}


class Stop:
    """Represents an outing stop with cost, duration, slot, category, and vibe."""

    def __init__(
        self,
        stop_id: int,
        name: str,
        cost: int,
        duration_hrs: float,
        time_slot: str,
        category: str = "Fun",
        emoji: str = "📍",
        rating: float = 4.4,
        vibe: str = "Great hangout spot",
    ):
        self.stop_id = stop_id
        self.name = name.strip()
        self.cost = int(cost)
        self.duration_hrs = float(duration_hrs)
        self.time_slot = time_slot
        self.category = category
        self.emoji = emoji
        self.rating = float(rating)
        self.vibe = vibe

    def get_cost(self, group_size: int = 1, apply_discount: bool = False) -> int:
        """Returns cost per person; applies 10% group discount for 4+ friends when enabled."""
        if apply_discount and group_size >= 4 and self.cost > 0:
            return int(round(self.cost * 0.90))
        return self.cost

    def __repr__(self) -> str:
        return f"{self.emoji} {self.name} (₹{self.cost}, {self.duration_hrs} hrs)"


class FreeStop(Stop):
    """Outing stop with zero entry cost."""

    def __init__(
        self,
        stop_id: int,
        name: str,
        duration_hrs: float,
        time_slot: str,
        category: str = "Outdoors",
        emoji: str = "🌿",
        rating: float = 4.6,
        vibe: str = "Free & relaxing",
    ):
        super().__init__(
            stop_id, name, 0, duration_hrs, time_slot, category=category, emoji=emoji, rating=rating, vibe=vibe
        )

    def get_cost(self, group_size: int = 1, apply_discount: bool = False) -> int:
        return 0


class Friend:
    """Stores a friend's budget, free time slots, and favorite must-do spots."""

    def __init__(self, name: str, max_budget: int, free_slots: list, must_do_stops: list):
        self.name = name.strip() if name.strip() else "Friend"
        self.max_budget = int(max_budget)
        self.free_slots = list(free_slots)
        self.must_do_stops = list(dict.fromkeys(must_do_stops))

    def __repr__(self) -> str:
        return f"{self.name} (Budget: ₹{self.max_budget})"


class TripPlan:
    """A complete conflict-free outing plan with schedule and happiness metrics."""

    def __init__(
        self,
        stops: list,
        per_stop_costs: list,
        travel_legs: list,
        activity_cost: int,
        travel_cost: int,
        travel_time_mins: int,
        total_time_hrs: float,
        score: int,
        discount_saved: int = 0,
        friend_matches: list = None,
        happiness_pct: int = 100,
    ):
        self.stops = stops
        self.per_stop_costs = per_stop_costs
        self.travel_legs = travel_legs  # mins between consecutive stops
        self.activity_cost = activity_cost
        self.travel_cost = travel_cost
        self.total_cost = activity_cost + travel_cost
        self.travel_time_mins = travel_time_mins
        self.total_time_hrs = total_time_hrs
        self.score = score
        self.discount_saved = discount_saved
        self.friend_matches = friend_matches or []  # list of (friend_name, matched_stops, missed_stops)
        self.happiness_pct = happiness_pct

    def build_schedule(self, start_time_obj) -> list:
        """
        Builds a realistic real-clock itinerary list of dicts.
        Automatically starts each slot at or after its realistic earliest time
        (Morning >= 9:00 AM, Afternoon >= 12:30 PM, Evening >= 5:00 PM).
        """
        today = datetime.today().date()
        current = datetime.combine(today, start_time_obj)
        schedule = []
        for idx, (stop, cost) in enumerate(zip(self.stops, self.per_stop_costs)):
            min_slot_time = SLOT_MIN_START.get(stop.time_slot)
            if min_slot_time is not None:
                earliest_dt = datetime.combine(today, min_slot_time)
                if current < earliest_dt:
                    current = earliest_dt

            end = current + timedelta(minutes=int(stop.duration_hrs * 60))
            travel_next = self.travel_legs[idx] if idx < len(self.travel_legs) else 0
            schedule.append({
                "start": current.strftime("%I:%M %p"),
                "end": end.strftime("%I:%M %p"),
                "stop": stop,
                "cost": cost,
                "travel_next": travel_next,
            })
            current = end + timedelta(minutes=travel_next)
        return schedule

    def to_text(self, rank: int = 1, trip_date: str = "", start_time_obj=None, group_size: int = 1) -> str:
        lines = [
            "================================================",
            f"  GROUP TRIP PLAN #{rank}  |  Score: {self.score} pts",
            "================================================",
        ]
        if trip_date:
            lines.append(f"Date            : {trip_date}")
        lines.append(f"Group Size      : {group_size} friends")
        lines.append(f"Happiness       : {self.happiness_pct}%")
        lines.append(f"Route           : {' -> '.join(s.name for s in self.stops)}")
        lines.append("------------------------------------------------")

        if start_time_obj is not None:
            for i, item in enumerate(self.build_schedule(start_time_obj), start=1):
                s = item["stop"]
                lines.append(f"  {i}. {item['start']} - {item['end']} | {s.name} (Rs. {item['cost']}/person)")
                if item["travel_next"] > 0:
                    lines.append(f"       -> Travel: {item['travel_next']} mins")
        else:
            for i, (s, cost) in enumerate(zip(self.stops, self.per_stop_costs), start=1):
                lines.append(f"  {i}. {s.name} ({s.time_slot}, {s.duration_hrs} hrs) - Rs. {cost}/person")

        lines.append("------------------------------------------------")
        lines.append(f"Activity Cost   : Rs. {self.activity_cost} / person")
        lines.append(f"Travel Cost     : Rs. {self.travel_cost} / person ({self.travel_time_mins} mins)")
        if self.discount_saved > 0:
            lines.append(f"Group Discount  : -Rs. {self.discount_saved} / person saved (10% off)")
        lines.append(f"TOTAL PER PERSON: Rs. {self.total_cost}")
        lines.append(f"TOTAL GROUP BILL: Rs. {self.total_cost * group_size}")
        lines.append(f"ESTIMATED TIME  : {self.total_time_hrs} hours")
        lines.append("================================================")
        return "\n".join(lines) + "\n"

    def __repr__(self) -> str:
        return f"TripPlan({len(self.stops)} stops, ₹{self.total_cost}, {self.happiness_pct}% happy)"
