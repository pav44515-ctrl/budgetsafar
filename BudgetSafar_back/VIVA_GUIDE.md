# BudgetSafar — Viva Prep & Project Guide

> **One-line pitch:** *BudgetSafar is a MakeMyTrip-inspired, conflict-free group outing planner built with Python, OOP, Sets, NumPy, File Handling, Matplotlib PDF export, and Streamlit — without using pandas.*

---

## 1. How to Run
```powershell
& "D:\Games\python.exe" -m streamlit run D:\Project\Project\BudgetSafar_back\main.py
```
- **URL:** `http://localhost:8501`
- **Demo Account:** Username `demo` | Password `demo123` (or create a new account in **Sign Up**)

---

## 2. Project Architecture & Syllabus Mapping (Units 1–10)

| File | Purpose | Syllabus Concepts Used |
| :--- | :--- | :--- |
| `main.py` | Streamlit web UI, Login gate, City search bar, Package cards, Saved Trips sidebar | **Unit 10:** `set_page_config`, `sidebar`, `columns`, `expander`, `container`, `radio`, `selectbox`, `multiselect`, `slider`, `date_input`, `time_input`, `button`, `download_button`, `markdown`, `code`, `warning`/`error`/`info`/`success` |
| `auth.py` | Local Sign Up & Login with salted SHA-256 hashing (`users.json`) | **Unit 6:** File Handling (`with open`, `'r'`/`'w'`), **Unit 7:** `os.path`, **Unit 8:** `try/except`, **Built-in:** `hashlib`, `secrets`, `json` |
| `saved_trips.py` | Per-user Save / Reload / Delete trip packages (`saved_trips.json`) | **Unit 6:** File Handling, **Unit 5:** Dictionaries & Lists, **Unit 8:** `try/except` |
| `models.py` | OOP classes: `Stop`, `FreeStop`, `Friend`, `TripPlan` with realistic slot-aware clock schedule | **Unit 8:** Classes, `__init__`, instance methods; **Unit 9:** Inheritance (`FreeStop(Stop)` + `super()`), Method Overriding (`get_cost()`), Composition (`TripPlan` contains `Stop` objects) |
| `data.py` | 8 Cities (*Ahmedabad, Surat, Vadodara, Mumbai, Pune, Jaipur, Bengaluru, Delhi*), 10 stops per city, presets, and 10×10 NumPy travel matrix | **Unit 4–5:** Lists, Dicts, Strings; **Unit 9:** NumPy (`np.array`, `np.zeros`, `.shape`, 2D indexing, `np.where`) |
| `planner.py` | Conflict-free combination finder, Set intersection for common slots, Vibe ranking, WhatsApp invite builder | **Unit 1–3:** Loops, conditionals, functions; **Unit 5:** Sets (`&`), Dict counting (`.get()`), `lambda` + `sorted`/`min`/`max(key=...)`; **Unit 8:** Custom exception `TripConflictError` |
| `pdf_export.py` | Generates crisp A4 vector PDF vouchers with everyone's name, timeline & equal split | **Unit 10:** Matplotlib PDF backend (`plt.figure`, `savefig(format="pdf")`, `plt.close`), `io.BytesIO` |

*(No `pandas` is used anywhere — strictly following the T4 syllabus guideline.)*

---

## 3. 1-Minute Live Demo Script (Impressive Viva Flow)
1. **Login Screen:** Sign in with `demo` / `demo123` (mention salted SHA-256 hashing in `users.json`).
2. **City Switch:** Select **`Ahmedabad`** (or switch to **`Mumbai`** / **`Pune`** / **`Jaipur`** / **`Bengaluru`** / **`Delhi`** / **`Surat`** / **`Vadodara`**) and open **Explore Popular Outing Destinations**.
3. **1-Click Preset:** Pick **`🎓 College Squad (4 Friends)`** in the sidebar.
4. **Search:** Pick a Vibe (e.g. **`Foodie Trail`**) and click **`SEARCH BEST PACKAGES`**.
5. **Show Highlights:**
   - **Realistic clock timings** (Evening stops start from `5:00 PM`, never `10:00 AM`!)
   - **10% Group Discount** auto-applied for 4+ friends
   - **WhatsApp Invite** copy box
   - **Save Trip** → show it appearing under **`My Saved Trips`** in the sidebar (persists even after Logout/Login!)
   - **Download PDF Voucher** → open the PDF showing **all 4 travellers' names, preferences, timeline, and equal fare split**!
6. **Conflict Handling:** Remove all Evening slots from 1 friend and search again to show the **smart partial-match compromise hint**!

---

## 4. Top 15 Likely Viva Questions & Crisp Answers

1. **What problem does BudgetSafar solve?**
   It finds conflict-free group outing plans when friends have different budgets, free time slots, and must-do spots — automatically splitting the bill equally and exporting a shareable PDF voucher.

2. **Why didn't you use `pandas`?**
   Our T4 syllabus specifically notes that `pandas` is not part of the syllabus, so all data is stored cleanly in Python **lists, dictionaries, tuples, sets, OOP objects, and NumPy arrays**.

3. **How do you find common free time slots among all friends?**
   Using **Python Set intersection (`&`)** inside `planner.py`. If the resulting set is empty, a custom exception `TripConflictError` is raised along with the best partial-match slot suggestion.

4. **How is the group budget decided?**
   `group_budget = min(f.max_budget for f in friends)` — the lowest budget in the group so no friend is left out.

5. **Where is OOP used in your project?**
   - **Classes & Objects:** `Stop`, `Friend`, `TripPlan` in `models.py`
   - **Inheritance:** `FreeStop(Stop)` inherits from `Stop` using `super()`
   - **Method Overriding:** `FreeStop.get_cost()` always returns `0`, while `Stop.get_cost()` applies an optional 10% group discount for 4+ friends
   - **Composition:** `TripPlan` holds a list of `Stop` objects

6. **Where is NumPy used?**
   In `data.py`: `TRAVEL_TIME_MATRIX` is a 10×10 2D `np.array` storing travel minutes between stops. We also use `np.zeros()` to dynamically expand the matrix for custom spots, and **`np.where(costs <= group_budget)`** to count affordable spots.

7. **How are custom exceptions used?**
   `TripConflictError(Exception)` in `planner.py` stores both `message` and a smart `hint` (e.g., which slot has the maximum free friends, or exact extra ₹ needed). `main.py` catches it with `try/except` and displays clean feedback instead of crashing.

8. **How does the slot-aware clock timeline avoid impossible timings?**
   In `TripPlan.build_schedule()`, each slot has an earliest realistic start time (`Morning ≥ 9:00 AM`, `Afternoon ≥ 12:30 PM`, `Evening ≥ 5:00 PM`). If the previous clock time is earlier, it jumps to that slot's realistic start time.

9. **How does Login security work in `auth.py`?**
   Passwords are never stored as plain text. Each user gets a random **salt** (`secrets.token_hex(8)`) combined with the password and hashed via **SHA-256** (`hashlib.sha256`), then compared safely with `secrets.compare_digest()`.

10. **Where is File Handling (Unit 6) used?**
    In `auth.py` (`users.json`) and `saved_trips.py` (`saved_trips.json`), using `with open(..., "r"/"w", encoding="utf-8")` wrapped in `try/except` to persist accounts and saved trips across restarts.

11. **How is the PDF voucher generated without extra libraries?**
    Using **Matplotlib's built-in PDF backend** (`fig.savefig(buf, format="pdf")`) into an in-memory `io.BytesIO` buffer, passed directly to Streamlit's `st.download_button(mime="application/pdf")`.

12. **Why do you use `st.session_state` in Streamlit?**
    Streamlit re-runs `main.py` from top to bottom on every button click. `st.session_state` preserves login status, selected city, custom stops, and generated packages across reruns.

13. **How do you rank the outing packages?**
    Using **`lambda` with `.sort(key=...)`**: by `Best Match` (must-do votes + vibe bonus + stop count), `Happiest Group` (must-do match %), `Lowest Cost`, or `Shortest Time`.

14. **How do you prevent past dates in Travel Date?**
    By passing `min_value=date.today()` to `st.date_input()`.

15. **What happens if a user switches cities after picking Must-Do stops?**
    The app automatically clears incompatible Must-Do stops and old search results, loads the new city's 10 destinations and matching presets, and updates the PDF voucher header to show the new city name.
