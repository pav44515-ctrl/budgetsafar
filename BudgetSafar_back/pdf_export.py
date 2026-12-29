"""
MakeMyTrip-Styled A4 PDF Booking Voucher Generator for BudgetSafar.
Uses Matplotlib's built-in PDF backend (no extra packages needed, zero pandas).
Produces crisp vector PDFs with every traveller's name, budget, preferences,
itinerary timeline, and equal expense split.
"""

import io
from datetime import datetime, time as dtime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle


# MakeMyTrip-inspired palette
NAVY = "#0B2545"
NAVY_DARK = "#051322"
BLUE = "#065AF3"
SKY = "#008CFF"
SKY_SOFT = "#EFF6FF"
BLUE_BORDER = "#BFDBFE"
RED_BADGE = "#EB2026"
SLATE_900 = "#0F172A"
SLATE_700 = "#334155"
SLATE_500 = "#64748B"
SLATE_200 = "#E2E8F0"
SLATE_50 = "#F8FAFC"
AMBER = "#D97706"
AMBER_SOFT = "#FFFBEB"
TEAL = "#0284C7"
WHITE = "#FFFFFF"


def _draw_rounded_box(ax, x, y, w, h, facecolor=WHITE, edgecolor=SLATE_200, lw=0.9, radius=0.012, zorder=2):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        transform=ax.transAxes,
        zorder=zorder,
    )
    ax.add_patch(box)
    return box


def _safe_short(text: str, max_chars: int) -> str:
    text = (text or "").strip()
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def generate_trip_pdf(
    plan,
    friends: list,
    rank: int = 1,
    trip_date: str = "",
    start_time_obj=None,
    group_budget: int = 0,
    title_label: str = "",
    subtitle_label: str = "",
) -> bytes:
    """Renders a MakeMyTrip-style A4 vector PDF itinerary voucher and returns bytes."""
    group_size = max(1, len(friends))
    heading = title_label or f"Package #{rank}"
    date_display = trip_date or datetime.today().strftime("%Y-%m-%d")
    time_display = start_time_obj.strftime("%I:%M %p") if start_time_obj else "10:00 AM"
    banner_tag = subtitle_label.upper() if subtitle_label else "GROUP OUTING VOUCHER"

    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=WHITE, edgecolor="none", transform=ax.transAxes, zorder=0))

    # ==========================================================
    # 1. MAKEMYTRIP-STYLE NAVY HEADER BANNER
    # ==========================================================
    ax.add_patch(Rectangle((0, 0.855), 1, 0.145, facecolor=NAVY, edgecolor="none", transform=ax.transAxes, zorder=1))
    ax.add_patch(Circle((0.94, 0.96), 0.085, facecolor="#15457B", alpha=0.55, edgecolor="none", transform=ax.transAxes, zorder=2))
    ax.add_patch(Circle((0.83, 0.865), 0.055, facecolor=SKY, alpha=0.22, edgecolor="none", transform=ax.transAxes, zorder=2))
    # Blue + Sky accent ribbon
    ax.add_patch(Rectangle((0, 0.849), 0.68, 0.006, facecolor=SKY, edgecolor="none", transform=ax.transAxes, zorder=3))
    ax.add_patch(Rectangle((0.68, 0.849), 0.32, 0.006, facecolor=RED_BADGE, edgecolor="none", transform=ax.transAxes, zorder=3))

    # BudgetSafar Brand Wordmark with signature red accent pill
    ax.text(0.06, 0.955, "Budget", fontsize=14, fontweight="bold", color=WHITE, va="center", transform=ax.transAxes, zorder=4)
    _draw_rounded_box(ax, 0.162, 0.941, 0.072, 0.026, facecolor=RED_BADGE, edgecolor=RED_BADGE, lw=0.4, radius=0.006, zorder=4)
    ax.text(0.198, 0.954, "Safar", fontsize=11.5, fontweight="bold", style="italic", color=WHITE, ha="center", va="center", transform=ax.transAxes, zorder=5)
    ax.text(0.248, 0.954, f"|  {banner_tag}", fontsize=8.0, fontweight="bold", color="#93C5FD", va="center", transform=ax.transAxes, zorder=4)

    schedule = plan.build_schedule(start_time_obj or dtime(10, 0))
    actual_start = schedule[0]["start"] if schedule else (start_time_obj.strftime("%I:%M %p") if start_time_obj else "10:00 AM")
    ax.text(0.06, 0.908, f"Outing Voucher — {heading}", fontsize=21.5, fontweight="bold", color=WHITE, transform=ax.transAxes, zorder=4)
    ax.text(0.06, 0.875, f"{date_display}  •  Starts at {actual_start}  •  {len(plan.stops)} Stops  •  {group_size} Travellers", fontsize=9.6, color="#CBD5E1", transform=ax.transAxes, zorder=4)

    # Top-right booking badge
    _draw_rounded_box(ax, 0.745, 0.905, 0.195, 0.042, facecolor=NAVY_DARK, edgecolor="#38BDF8", lw=0.9, radius=0.010, zorder=4)
    ax.text(0.8425, 0.926, f"{group_size} TRAVELLERS  •  {len(plan.stops)} STOPS", fontsize=7.6, fontweight="bold", color=WHITE, ha="center", va="center", transform=ax.transAxes, zorder=5)

    # ==========================================================
    # 2. KPI SUMMARY STRIP (4 Clean Blue/Navy Cards)
    # ==========================================================
    card_y = 0.768
    card_h = 0.066
    card_gap = 0.016
    card_w = (0.88 - 3 * card_gap) / 4

    kpis = [
        ("COST / PERSON", f"Rs. {plan.total_cost}", f"Travel: Rs. {plan.travel_cost}", SKY_SOFT, BLUE),
        ("GROUP TOTAL", f"Rs. {plan.total_cost * group_size}", f"Split x {group_size} travellers", SKY_SOFT, NAVY),
        ("EST. DURATION", f"{plan.total_time_hrs} hrs", f"{plan.travel_time_mins} mins travel", AMBER_SOFT, AMBER),
        ("SQUAD MATCH", f"{plan.happiness_pct}%", "Must-do satisfaction", "#F0F9FF", TEAL),
    ]
    for i, (label, value, sub, bg, accent) in enumerate(kpis):
        cx = 0.06 + i * (card_w + card_gap)
        _draw_rounded_box(ax, cx, card_y, card_w, card_h, facecolor=bg, edgecolor=SLATE_200, lw=0.8, radius=0.010, zorder=2)
        ax.add_patch(Rectangle((cx, card_y + card_h - 0.005), card_w, 0.005, facecolor=accent, edgecolor="none", transform=ax.transAxes, zorder=3))
        ax.text(cx + 0.014, card_y + 0.047, label, fontsize=6.9, fontweight="bold", color=SLATE_500, transform=ax.transAxes, zorder=4)
        ax.text(cx + 0.014, card_y + 0.024, value, fontsize=13.5, fontweight="bold", color=accent, transform=ax.transAxes, zorder=4)
        ax.text(cx + 0.014, card_y + 0.009, sub, fontsize=7.0, color=SLATE_500, transform=ax.transAxes, zorder=4)

    # ==========================================================
    # 3. TRAVELLERS TABLE (Everyone's Name!)
    # ==========================================================
    names_preview = ", ".join(f.name for f in friends)
    names_header_note = _safe_short(f"{group_size} Travellers: {names_preview}", 46)

    cursor_y = 0.740
    ax.text(0.06, cursor_y, "1.  TRAVELLERS & PREFERENCES", fontsize=10.2, fontweight="bold", color=NAVY, transform=ax.transAxes)
    ax.text(0.94, cursor_y, names_header_note, fontsize=7.6, color=SLATE_500, ha="right", transform=ax.transAxes)
    cursor_y -= 0.011

    match_lookup = {fname: (matched, missed) for fname, matched, missed in plan.friend_matches}

    col_x = [0.06, 0.092, 0.255, 0.352, 0.505, 0.805]
    headers = ["#", "TRAVELLER NAME", "BUDGET", "FREE SLOTS", "MUST-DO PICKS", "STATUS"]

    header_h = 0.023
    cursor_y -= header_h
    _draw_rounded_box(ax, 0.06, cursor_y, 0.88, header_h, facecolor=NAVY, edgecolor=NAVY, lw=0.5, radius=0.005, zorder=2)
    for cx, htxt in zip(col_x, headers):
        ax.text(cx + 0.007, cursor_y + header_h / 2, htxt, fontsize=6.9, fontweight="bold", color=WHITE, va="center", transform=ax.transAxes, zorder=3)

    row_h = 0.028 if group_size <= 5 else (0.0235 if group_size <= 7 else 0.0205)
    for idx, f in enumerate(friends):
        cursor_y -= row_h
        row_bg = SLATE_50 if idx % 2 == 0 else WHITE
        ax.add_patch(Rectangle((0.06, cursor_y), 0.88, row_h, facecolor=row_bg, edgecolor=SLATE_200, linewidth=0.5, transform=ax.transAxes, zorder=2))

        matched, missed = match_lookup.get(f.name, ([], []))
        if matched and not missed:
            status_txt, status_col = "All Matched", BLUE
        elif matched and missed:
            status_txt, status_col = f"{len(matched)}/{len(matched) + len(missed)} Matched", AMBER
        elif missed:
            status_txt, status_col = "Missed Pick", RED_BADGE
        else:
            status_txt, status_col = "Flexible", TEAL

        slots_txt = ", ".join(s[:3] for s in f.free_slots) if f.free_slots else "None"
        must_txt = ", ".join(f.must_do_stops) if f.must_do_stops else "Any spot"

        vals = [
            (str(idx + 1), SLATE_500, "normal"),
            (_safe_short(f.name, 20), SLATE_900, "bold"),
            (f"Rs. {f.max_budget}", SLATE_700, "bold"),
            (_safe_short(slots_txt, 18), SLATE_700, "normal"),
            (_safe_short(must_txt, 40), SLATE_700, "normal"),
            (status_txt, status_col, "bold"),
        ]
        for cx, (val, col, weight) in zip(col_x, vals):
            ax.text(cx + 0.007, cursor_y + row_h / 2, val, fontsize=7.5 if row_h >= 0.024 else 6.8, color=col, fontweight=weight, va="center", transform=ax.transAxes, zorder=3)

    # ==========================================================
    # 4. STEP-BY-STEP ITINERARY TIMELINE
    # ==========================================================
    cursor_y -= 0.030
    ax.text(0.06, cursor_y, "2.  DAY ITINERARY TIMELINE", fontsize=10.2, fontweight="bold", color=NAVY, transform=ax.transAxes)
    cursor_y -= 0.011

    schedule = plan.build_schedule(start_time_obj or dtime(10, 0))
    num_stops = len(schedule)

    split_h = 0.138 if group_size <= 6 else 0.145
    timeline_bottom_limit = 0.068 + split_h + 0.030
    avail_for_timeline = max(0.18, cursor_y - timeline_bottom_limit)
    travel_gap = 0.020 if num_stops <= 3 else (0.016 if num_stops == 4 else 0.0135)
    stop_card_h = min(0.062, (avail_for_timeline - max(0, num_stops - 1) * travel_gap) / max(1, num_stops))
    compact = stop_card_h < 0.049

    for i, item in enumerate(schedule, start=1):
        stop = item["stop"]
        cost = item["cost"]
        card_bottom = cursor_y - stop_card_h

        if i < num_stops:
            ax.plot([0.088, 0.088], [card_bottom, card_bottom - travel_gap], color="#93C5FD", lw=2.2, transform=ax.transAxes, zorder=1)

        circle_cy = card_bottom + stop_card_h / 2
        badge_r = 0.0145 if not compact else 0.0125
        ax.add_patch(Circle((0.088, circle_cy), badge_r, facecolor=BLUE, edgecolor=WHITE, lw=1.3, transform=ax.transAxes, zorder=4))
        ax.text(0.088, circle_cy, str(i), fontsize=8.5 if not compact else 7.8, fontweight="bold", color=WHITE, ha="center", va="center", transform=ax.transAxes, zorder=5)

        _draw_rounded_box(ax, 0.122, card_bottom, 0.818, stop_card_h, facecolor=SLATE_50, edgecolor=SLATE_200, lw=0.85, radius=0.009, zorder=2)

        slot_color = {"Morning": SKY, "Afternoon": AMBER, "Evening": NAVY}.get(stop.time_slot, BLUE)
        ax.add_patch(Rectangle((0.122, card_bottom + 0.006), 0.0055, stop_card_h - 0.012, facecolor=slot_color, edgecolor="none", transform=ax.transAxes, zorder=3))

        ax.text(0.142, card_bottom + stop_card_h * 0.77, f"{item['start']} - {item['end']}   |   {stop.time_slot.upper()}", fontsize=6.5 if compact else 7.1, fontweight="bold", color=slot_color, va="center", transform=ax.transAxes, zorder=4)
        ax.text(0.142, card_bottom + stop_card_h * 0.49, stop.name, fontsize=9.4 if compact else 11.0, fontweight="bold", color=NAVY, va="center", transform=ax.transAxes, zorder=4)
        ax.text(0.142, card_bottom + stop_card_h * 0.21, f"{stop.category}  •  {stop.duration_hrs} hrs  •  {stop.vibe}", fontsize=6.3 if compact else 7.1, color=SLATE_500, va="center", transform=ax.transAxes, zorder=4)

        price_txt = "FREE" if cost == 0 else f"Rs. {cost}"
        pill_bg = "#F0F9FF" if cost == 0 else SKY_SOFT
        pill_fg = TEAL if cost == 0 else BLUE
        pill_h = 0.024 if not compact else 0.021
        _draw_rounded_box(ax, 0.822, circle_cy - pill_h / 2, 0.100, pill_h, facecolor=pill_bg, edgecolor=pill_fg, lw=0.65, radius=0.007, zorder=4)
        ax.text(0.872, circle_cy, price_txt, fontsize=8.0 if not compact else 7.5, fontweight="bold", color=pill_fg, ha="center", va="center", transform=ax.transAxes, zorder=5)

        cursor_y = card_bottom

        if item["travel_next"] > 0 and i < num_stops:
            mid_y = cursor_y - travel_gap / 2
            chip_h = min(0.0155, travel_gap * 0.82)
            _draw_rounded_box(ax, 0.135, mid_y - chip_h / 2, 0.175, chip_h, facecolor=SKY_SOFT, edgecolor=BLUE_BORDER, lw=0.65, radius=0.005, zorder=3)
            ax.text(0.2225, mid_y, f"Travel: {item['travel_next']} mins", fontsize=6.2 if compact else 6.8, fontweight="bold", color=NAVY, ha="center", va="center", transform=ax.transAxes, zorder=4)
            cursor_y -= travel_gap

    # ==========================================================
    # 5. BILL SUMMARY & EACH TRAVELLER'S SHARE
    # ==========================================================
    split_y = max(0.064, min(cursor_y - 0.032 - split_h, 0.165))
    ax.text(0.06, split_y + split_h + 0.010, "3.  FARE SUMMARY & EQUAL SPLIT", fontsize=10.2, fontweight="bold", color=NAVY, transform=ax.transAxes)

    _draw_rounded_box(ax, 0.06, split_y, 0.88, split_h, facecolor=SKY_SOFT, edgecolor=BLUE_BORDER, lw=1.0, radius=0.012, zorder=2)

    lx = 0.082
    ty = split_y + split_h - 0.024
    ax.text(lx, ty, "Activity Fare / person", fontsize=8.0, color=SLATE_700, transform=ax.transAxes, zorder=3)
    ax.text(0.39, ty, f"Rs. {plan.activity_cost}", fontsize=8.3, fontweight="bold", color=SLATE_900, ha="right", transform=ax.transAxes, zorder=3)

    ty -= 0.021
    ax.text(lx, ty, f"Travel Fare ({plan.travel_time_mins} mins)", fontsize=8.0, color=SLATE_700, transform=ax.transAxes, zorder=3)
    ax.text(0.39, ty, f"Rs. {plan.travel_cost}", fontsize=8.3, fontweight="bold", color=SLATE_900, ha="right", transform=ax.transAxes, zorder=3)

    if plan.discount_saved > 0:
        ty -= 0.021
        ax.text(lx, ty, "Group Discount (10% off)", fontsize=8.0, color=BLUE, fontweight="bold", transform=ax.transAxes, zorder=3)
        ax.text(0.39, ty, f"-Rs. {plan.discount_saved}", fontsize=8.3, fontweight="bold", color=BLUE, ha="right", transform=ax.transAxes, zorder=3)

    ty -= 0.011
    ax.plot([lx, 0.39], [ty, ty], color="#93C5FD", lw=0.9, transform=ax.transAxes, zorder=3)

    ty -= 0.022
    ax.text(lx, ty, "TOTAL PER PERSON", fontsize=8.6, fontweight="bold", color=NAVY, transform=ax.transAxes, zorder=3)
    ax.text(0.39, ty, f"Rs. {plan.total_cost}", fontsize=10.4, fontweight="bold", color=BLUE, ha="right", transform=ax.transAxes, zorder=3)

    ty -= 0.019
    ax.text(lx, ty, f"Group Total ({group_size}x): Rs. {plan.total_cost * group_size}", fontsize=7.4, color=SLATE_500, transform=ax.transAxes, zorder=3)

    ax.plot([0.422, 0.422], [split_y + 0.015, split_y + split_h - 0.015], color=BLUE_BORDER, lw=1.0, transform=ax.transAxes, zorder=3)

    ax.text(0.445, split_y + split_h - 0.022, "EACH TRAVELLER'S SHARE", fontsize=7.3, fontweight="bold", color=NAVY, transform=ax.transAxes, zorder=3)

    share_cols = 2 if group_size <= 6 else 3
    pill_area_w = 0.474
    pgap_x = 0.010
    pw = (pill_area_w - (share_cols - 1) * pgap_x) / share_cols
    ph = 0.024 if group_size <= 6 else 0.023
    pgap_y = 0.007

    start_px = 0.445
    start_py = split_y + split_h - 0.054
    for idx, f in enumerate(friends):
        row = idx // share_cols
        col = idx % share_cols
        px = start_px + col * (pw + pgap_x)
        py = start_py - row * (ph + pgap_y)
        _draw_rounded_box(ax, px, py, pw, ph, facecolor=WHITE, edgecolor=BLUE_BORDER, lw=0.7, radius=0.006, zorder=3)
        raw_name = f.name
        if share_cols == 3 and len(raw_name) > 10:
            parts = raw_name.split()
            raw_name = f"{parts[0]} {parts[1][0]}." if len(parts) > 1 else raw_name
        label_name = _safe_short(raw_name, 16 if share_cols == 2 else 12)
        ax.text(px + 0.008, py + ph / 2, label_name, fontsize=7.3 if share_cols == 2 else 6.4, fontweight="bold", color=NAVY, va="center", transform=ax.transAxes, zorder=4)
        ax.text(px + pw - 0.008, py + ph / 2, f"Rs. {plan.total_cost}", fontsize=7.2 if share_cols == 2 else 6.2, fontweight="bold", color=BLUE, ha="right", va="center", transform=ax.transAxes, zorder=4)

    # ==========================================================
    # 6. FOOTER
    # ==========================================================
    ax.plot([0.06, 0.94], [0.044, 0.044], color=SLATE_200, lw=0.9, transform=ax.transAxes)
    ax.text(0.06, 0.026, "BudgetSafar — Conflict-Free Group Trip Voucher", fontsize=7.6, color=SLATE_500, transform=ax.transAxes)
    ax.text(0.94, 0.026, f"Date: {date_display}  •  Have a great outing!", fontsize=7.6, color=SLATE_500, ha="right", transform=ax.transAxes)

    buf = io.BytesIO()
    fig.savefig(buf, format="pdf")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
