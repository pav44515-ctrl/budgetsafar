// =============================================================
// BudgetSafar — External ES6 JavaScript Engine
// Uses syllabus Chapter 8 concepts: let/const, template literals,
// arrow functions, spread (...), rest (...args), default params,
// DOM (getElementById / style), console.log, alert/confirm.
// =============================================================

const USERS_KEY = "budgetsafar_users_v1";
const SESSION_KEY = "budgetsafar_session_v1";
const SAVED_TRIPS_KEY = "budgetsafar_saved_trips_v1";
const API_BASE = "http://127.0.0.1:8502/api";

// Application State
const state = {
  currentUser: null,
  dbOnline: false,
  savedTripsCache: [],
  city: "Ahmedabad",
  vibe: "Balanced",
  slotFilter: "All",
  spotSearch: "",
  categories: [...ALL_CATEGORIES],
  customStops: [],
  friends: [
    { name: "Traveller 1", budget: 650, slots: [...ALL_SLOTS], mustDo: [] },
    { name: "Traveller 2", budget: 650, slots: [...ALL_SLOTS], mustDo: [] },
    { name: "Traveller 3", budget: 650, slots: [...ALL_SLOTS], mustDo: [] },
  ],
  lastResult: null,
  surprisePlan: null,
};

// ---------- XAMPP MySQL Python API Client ----------
const apiRequest = async (path, options = {}) => {
  try {
    const resp = await fetch(`${API_BASE}/${path}`, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    const data = await resp.json().catch(() => ({ ok: false, message: "Invalid JSON response" }));
    return { status: resp.status, ...data };
  } catch {
    return { ok: false, networkError: true, message: "Unable to reach BudgetSafar backend API." };
  }
};

const checkDbStatus = async () => {
  const badge = document.getElementById("dbStatusBadge");
  const res = await apiRequest("status");
  state.dbOnline = Boolean(res.ok && res.dbOnline);
  if (badge) {
    if (state.dbOnline) {
      badge.className = "text-center small text-success fw-semibold mb-2";
      badge.innerHTML = `<i class="bi bi-database-check me-1"></i> MySQL Connected (${escapeHtml(res.database || "budgetsafar")})`;
    } else {
      badge.className = "text-center small text-warning-emphasis mb-2";
      badge.innerHTML = `<i class="bi bi-hdd me-1"></i> Local mode (start XAMPP MySQL &amp; backend)`;
    }
  }
  return state.dbOnline;
};

const loadCustomStopsFromDb = async (cityName) => {
  if (!state.dbOnline) {
    state.customStops = [];
    return;
  }
  const res = await apiRequest(`stops?city=${encodeURIComponent(cityName)}`);
  if (res.ok && Array.isArray(res.stops)) {
    state.customStops = res.stops;
  }
};

const loadSavedTripsFromDb = async () => {
  if (!state.currentUser || !state.dbOnline) {
    state.savedTripsCache = getLocalUserSavedTrips();
    return;
  }
  const res = await apiRequest(`trips?username=${encodeURIComponent(state.currentUser.username)}`);
  if (res.ok && Array.isArray(res.trips)) {
    state.savedTripsCache = res.trips;
  } else {
    state.savedTripsCache = getLocalUserSavedTrips();
  }
};

// ---------- Toast Helper ----------
const showToast = (msg, variant = "primary") => {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const el = document.createElement("div");
  el.className = `toast align-items-center text-bg-${variant} border-0 shadow`;
  el.setAttribute("role", "status");
  el.setAttribute("aria-live", "polite");
  el.innerHTML = `
    <div class="d-flex">
      <div class="toast-body fw-semibold small">${escapeHtml(msg)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
    </div>`;
  container.appendChild(el);
  if (window.bootstrap && window.bootstrap.Toast) {
    const t = new window.bootstrap.Toast(el, { delay: 2600 });
    el.addEventListener("hidden.bs.toast", () => el.remove());
    t.show();
  } else {
    el.classList.add("show");
    setTimeout(() => el.remove(), 2600);
  }
};

// ---------- ES6 Helpers (Rest, Spread, Arrow, Default Params) ----------
const sumValues = (...nums) => nums.reduce((total, n) => total + n, 0);

// Matches Python 3's round() (round-half-to-even / banker's rounding)
// so frontend ₹ amounts and % match backend output identically!
const pyRound = (num) => {
  const scaled = Number(num.toPrecision(12));
  const floor = Math.floor(scaled);
  const diff = scaled - floor;
  if (Math.abs(diff - 0.5) < 1e-9) {
    return floor % 2 === 0 ? floor : floor + 1;
  }
  return Math.round(scaled);
};

const getEffectiveCost = (stop, groupSize = 1, applyDiscount = true) => {
  if (stop.cost === 0) return 0;
  if (applyDiscount && groupSize >= 4) return pyRound(stop.cost * 0.9);
  return stop.cost;
};

const getTravelTime = (aId, bId) => {
  const n = TRAVEL_TIME_MATRIX.length;
  if (aId < n && bId < n) return TRAVEL_TIME_MATRIX[aId][bId];
  return 10 + ((Math.abs(aId - bId) * 6) % 20);
};

const formatClock = (totalMins) => {
  const wrapped = ((totalMins % 1440) + 1440) % 1440;
  const h24 = Math.floor(wrapped / 60);
  const mins = wrapped % 60;
  const period = h24 >= 12 ? "PM" : "AM";
  const h12 = h24 % 12 === 0 ? 12 : h24 % 12;
  return `${String(h12).padStart(2, "0")}:${String(mins).padStart(2, "0")} ${period}`;
};

const parseStartTime = (timeStr = "10:00") => {
  const [h, m] = timeStr.split(":").map(Number);
  return (h || 0) * 60 + (m || 0);
};

const buildSchedule = (stops, travelLegs, startTimeStr = "10:00") => {
  let current = parseStartTime(startTimeStr);
  return stops.map((stop, idx) => {
    const minStart = SLOT_MIN_START[stop.slot] ?? 0;
    if (current < minStart) current = minStart;
    const end = current + Math.round(stop.durationHrs * 60);
    const travelNext = travelLegs[idx] || 0;
    const row = {
      start: formatClock(current),
      end: formatClock(end),
      stop,
      travelNext,
    };
    current = end + travelNext;
    return row;
  });
};

const getActiveStops = () => [...CITY_DATA[state.city].stops, ...state.customStops];

const getTodayISO = () => {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
};

// Simple deterministic hash for demo client-side auth storage
const simpleHash = (text) => {
  let h = 2166136261;
  for (let i = 0; i < text.length; i += 1) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(16);
};

const escapeHtml = (str = "") =>
  String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");

// ---------- Authentication (localStorage + Demo User) ----------
const loadUsers = () => {
  let users = {};
  const raw = localStorage.getItem(USERS_KEY);
  if (raw) {
    try {
      users = JSON.parse(raw) || {};
    } catch {
      users = {};
    }
  }
  const demoHash = simpleHash("demo:demo123");
  if (!users.demo || users.demo.hash !== demoHash) {
    users.demo = { fullName: "Demo Traveller", hash: demoHash };
    localStorage.setItem(USERS_KEY, JSON.stringify(users));
  }
  return users;
};

const showAuthAlert = (msg, type = "danger") => {
  const box = document.getElementById("authAlert");
  box.className = `alert alert-${type} alert-dismissible fade show py-2 small`;
  box.innerHTML = `${escapeHtml(msg)}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
};

const enterApp = async (user) => {
  state.currentUser = user;
  localStorage.setItem(SESSION_KEY, JSON.stringify(user));
  state.friends[0].name = user.fullName;

  document.getElementById("authView").classList.add("d-none");
  document.getElementById("appView").classList.remove("d-none");
  document.getElementById("navUserName").textContent = user.fullName;

  await loadCustomStopsFromDb(state.city);
  await loadSavedTripsFromDb();

  console.log(`BudgetSafar: Logged in as @${user.username} (MySQL: ${state.dbOnline ? "online" : "offline"})`);
  renderAll();
};

const setupAuthUI = () => {
  const tabLogin = document.getElementById("tabLoginBtn");
  const tabSignup = document.getElementById("tabSignupBtn");
  const loginForm = document.getElementById("loginForm");
  const signupForm = document.getElementById("signupForm");
  const alertBox = document.getElementById("authAlert");

  tabLogin.addEventListener("click", () => {
    tabLogin.classList.add("active");
    tabSignup.classList.remove("active");
    loginForm.classList.remove("d-none");
    signupForm.classList.add("d-none");
    alertBox.className = "d-none";
  });

  tabSignup.addEventListener("click", () => {
    tabSignup.classList.add("active");
    tabLogin.classList.remove("active");
    signupForm.classList.remove("d-none");
    loginForm.classList.add("d-none");
    alertBox.className = "d-none";
  });

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = document.getElementById("loginUsername").value.trim().toLowerCase();
    const password = document.getElementById("loginPassword").value;
    if (!username || !password) {
      showAuthAlert("Please enter both username and password.");
      return;
    }

    if (state.dbOnline) {
      const res = await apiRequest("auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
      });
      if (!res.networkError) {
        if (!res.ok) {
          showAuthAlert(res.message || "Invalid username or password. Try demo / demo123.");
          return;
        }
        await enterApp(res.user);
        return;
      }
      state.dbOnline = false;
    }

    // Fallback: localStorage
    const users = loadUsers();
    const record = users[username];
    if (!record || record.hash !== simpleHash(`${username}:${password}`)) {
      showAuthAlert("Invalid username or password. Try demo / demo123.");
      return;
    }
    await enterApp({ username, fullName: record.fullName });
  });

  signupForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fullName = document.getElementById("regName").value.trim();
    const username = document.getElementById("regUsername").value.trim().toLowerCase();
    const password = document.getElementById("regPassword").value;
    const confirmPass = document.getElementById("regConfirm").value;

    if (!fullName || !username || !password) {
      showAuthAlert("Please fill in all fields.");
      return;
    }
    if (username.length < 3 || username.includes(" ")) {
      showAuthAlert("Username must be at least 3 characters with no spaces.");
      return;
    }
    if (password.length < 4) {
      showAuthAlert("Password must be at least 4 characters long.");
      return;
    }
    if (password !== confirmPass) {
      showAuthAlert("Passwords do not match.");
      return;
    }

    if (state.dbOnline) {
      const res = await apiRequest("auth/register", {
        method: "POST",
        body: JSON.stringify({
          fullName,
          username,
          password,
          confirmPassword: confirmPass,
        }),
      });
      if (!res.networkError) {
        if (!res.ok) {
          showAuthAlert(res.message || "Registration failed.");
          return;
        }
        signupForm.reset();
        tabLogin.click();
        showAuthAlert(res.message || `Account created for ${fullName}! Please log in now.`, "success");
        return;
      }
      state.dbOnline = false;
    }

    // Fallback: localStorage
    const users = loadUsers();
    if (users[username]) {
      showAuthAlert(`Username '${username}' is already taken. Please log in.`);
      return;
    }
    users[username] = { fullName, hash: simpleHash(`${username}:${password}`) };
    localStorage.setItem(USERS_KEY, JSON.stringify(users));
    signupForm.reset();
    tabLogin.click();
    showAuthAlert(`Account created locally for ${fullName}! Please log in now.`, "success");
  });

  const togglePassBtn = document.getElementById("toggleLoginPass");
  if (togglePassBtn) {
    togglePassBtn.addEventListener("click", () => {
      const inp = document.getElementById("loginPassword");
      const isPass = inp.type === "password";
      inp.type = isPass ? "text" : "password";
      togglePassBtn.innerHTML = isPass ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
    });
  }

  document.getElementById("logoutBtn").addEventListener("click", () => {
    if (!confirm("Are you sure you want to logout from BudgetSafar?")) return;
    localStorage.removeItem(SESSION_KEY);
    state.currentUser = null;
    state.lastResult = null;
    state.surprisePlan = null;
    document.getElementById("appView").classList.add("d-none");
    document.getElementById("authView").classList.remove("d-none");
    document.getElementById("loginPassword").value = "";
  });
};

// ---------- Combinations & Conflict-Free Planner ----------
const getCombinations = (arr, k) => {
  const result = [];
  const helper = (start, chosen) => {
    if (chosen.length === k) {
      result.push([...chosen]);
      return;
    }
    for (let i = start; i <= arr.length - (k - chosen.length); i += 1) {
      chosen.push(arr[i]);
      helper(i + 1, chosen);
      chosen.pop();
    }
  };
  helper(0, []);
  return result;
};

const findBestPartialSlotHint = (friends) => {
  let bestSlot = "";
  let bestPeople = [];
  ALL_SLOTS.forEach((slot) => {
    const free = friends.filter((f) => f.slots.includes(slot)).map((f) => f.name);
    if (free.length > bestPeople.length) {
      bestSlot = slot;
      bestPeople = free;
    }
  });
  if (bestPeople.length === 0) return "Select at least one free time slot for each traveller.";
  const busy = friends.filter((f) => !bestPeople.includes(f.name)).map((f) => f.name);
  return `Best compromise: <strong>${bestSlot}</strong> works for <strong>${bestPeople.length}/${friends.length}</strong> travellers (${escapeHtml(bestPeople.join(", "))}). Only <strong>${escapeHtml(busy.join(", "))}</strong> would need to adjust.`;
};

const generateBestPlans = () => {
  const friends = state.friends;
  const stops = getActiveStops();
  const maxStops = Number(document.getElementById("maxStopsInput").value);
  const sortBy = document.getElementById("sortSelect").value;
  const applyDiscount = document.getElementById("groupDiscountToggle").checked;
  const groupSize = friends.length;
  const groupBudget = Math.min(...friends.map((f) => f.budget));

  // Set intersection for common free slots
  let commonSlots = new Set(friends[0].slots);
  friends.slice(1).forEach((f) => {
    commonSlots = new Set([...commonSlots].filter((slot) => f.slots.includes(slot)));
  });

  if (commonSlots.size === 0) {
    return {
      error: "No common free time slot found for all travellers!",
      hint: findBestPartialSlotHint(friends),
    };
  }

  const orderedSlots = ALL_SLOTS.filter((s) => commonSlots.has(s));
  const validStops = stops.filter(
    (s) => commonSlots.has(s.slot) && (state.categories.length === 0 || state.categories.includes(s.category))
  );

  if (validStops.length === 0) {
    return {
      error: "No outing spots match your free slots and category filter.",
      hint: "Enable more categories or free time slots.",
    };
  }

  const voteCounts = {};
  friends.forEach((f) => {
    f.mustDo.forEach((name) => {
      voteCounts[name] = (voteCounts[name] || 0) + 1;
    });
  });

  const vibeCfg = TRIP_VIBES[state.vibe] || TRIP_VIBES.Balanced;
  const plans = [];

  for (let r = 1; r <= Math.min(maxStops, validStops.length); r += 1) {
    const combos = getCombinations(validStops, r);
    combos.forEach((combo) => {
      const ordered = [...combo].sort(
        (a, b) => (SLOT_ORDER[a.slot] - SLOT_ORDER[b.slot]) || (a.id - b.id)
      );
      const perStopCosts = ordered.map((s) => getEffectiveCost(s, groupSize, applyDiscount));
      const baseActivity = sumValues(...ordered.map((s) => s.cost));
      const activityCost = sumValues(...perStopCosts);
      const discountSaved = Math.max(0, baseActivity - activityCost);
      const activityHrs = sumValues(...ordered.map((s) => s.durationHrs));

      const travelLegs = [];
      let travelMins = 0;
      for (let i = 0; i < ordered.length - 1; i += 1) {
        const leg = getTravelTime(ordered[i].id, ordered[i + 1].id);
        travelLegs.push(leg);
        travelMins += leg;
      }
      const travelCost = travelMins; // ₹1 per min
      const totalCost = activityCost + travelCost;
      const totalTimeHrs = Number((activityHrs + travelMins / 60).toFixed(1));

      if (totalCost <= groupBudget) {
        const comboNames = new Set(ordered.map((s) => s.name));
        let totalMust = 0;
        let totalHit = 0;
        const friendMatches = friends.map((f) => {
          const matched = f.mustDo.filter((m) => comboNames.has(m));
          const missed = f.mustDo.filter((m) => !comboNames.has(m));
          totalMust += f.mustDo.length;
          totalHit += matched.length;
          return { name: f.name, matched, missed };
        });
        const happinessPct = totalMust === 0 ? 100 : pyRound((totalHit / totalMust) * 100);
        const votePts = sumValues(...ordered.map((s) => (voteCounts[s.name] || 0) * 12));
        let vibeBonus = sumValues(
          ...ordered.map((s) => (vibeCfg.preferredCategories.includes(s.category) ? 14 : 0))
        );
        if (state.vibe === "Ultra Saver") {
          vibeBonus += sumValues(...ordered.map((s) => (s.cost === 0 ? 10 : 0)));
        }
        const score = votePts + ordered.length * 2 + vibeBonus;

        plans.push({
          stops: ordered,
          perStopCosts,
          travelLegs,
          activityCost,
          travelCost,
          travelMins,
          totalCost,
          totalTimeHrs,
          discountSaved,
          happinessPct,
          friendMatches,
          score,
        });
      }
    });
  }

  if (plans.length === 0) {
    const cheapest = Math.min(...validStops.map((s) => getEffectiveCost(s, groupSize, applyDiscount)));
    const extra = Math.max(0, cheapest - groupBudget);
    return {
      error: `No plan fits within the ₹${groupBudget} group budget.`,
      hint: extra > 0 ? `Increasing the lowest budget by <strong>₹${extra}</strong> unlocks your first spot.` : "Try lowering Max Stops.",
    };
  }

  const effectiveSort = state.vibe === "Ultra Saver" && sortBy === "Best Match" ? "Lowest Cost" : sortBy;
  plans.sort((a, b) => {
    if (effectiveSort === "Lowest Cost") return (a.totalCost - b.totalCost) || (b.happinessPct - a.happinessPct);
    if (effectiveSort === "Shortest Time") return (a.totalTimeHrs - b.totalTimeHrs) || (a.totalCost - b.totalCost);
    if (effectiveSort === "Happiest Group") return (b.happinessPct - a.happinessPct) || (b.score - a.score);
    return (b.score - a.score) || (b.happinessPct - a.happinessPct) || (a.totalCost - b.totalCost);
  });

  const affordableCount = stops.filter((s) => s.cost <= groupBudget).length;

  return {
    plans: plans.slice(0, 3),
    allPlans: plans,
    totalValid: plans.length,
    commonSlots: orderedSlots,
    groupBudget,
    affordableCount,
    totalStopsCount: stops.length,
    city: state.city,
    vibeTitle: vibeCfg.title,
    tripDate: document.getElementById("tripDateInput").value,
    startTime: document.getElementById("startTimeInput").value || "10:00",
    friends: friends.map((f) => ({ ...f, slots: [...f.slots], mustDo: [...f.mustDo] })),
  };
};

// ---------- WhatsApp Invite Builder ----------
const buildWhatsAppInvite = (plan, meta, rank = 1) => {
  const schedule = buildSchedule(plan.stops, plan.travelLegs, meta.startTime);
  const actualStart = schedule[0]?.start || meta.startTime;
  const namesStr = meta.friends.map((f) => f.name).join(", ");
  const lines = schedule.map((item, i) => {
    const costTxt = plan.perStopCosts[i] === 0 ? "FREE" : `₹${plan.perStopCosts[i]}`;
    return `  ${i + 1}. ${item.start} — ${item.stop.emoji} ${item.stop.name} (${costTxt})`;
  });
  const disc = plan.discountSaved > 0 ? `\n🎉 Group discount saved ₹${plan.discountSaved}/person!` : "";
  return `BudgetSafar • ${meta.city} — ${meta.vibeTitle} (Package #${rank})
📅 Date: ${meta.tripDate} | 🕒 Starts: ${actualStart}
👥 Squad (${meta.friends.length}): ${namesStr}

Itinerary:
${lines.join("\n")}

💸 Cost: ₹${plan.totalCost}/person (Group total: ₹${plan.totalCost * meta.friends.length})
😊 Squad Match: ${plan.happinessPct}%${disc}
Reply IN if you're coming!`;
};

// ---------- Printable MakeMyTrip-Style PDF Voucher ----------
const openPrintableVoucher = (plan, meta, heading = "Package #1") => {
  const schedule = buildSchedule(plan.stops, plan.travelLegs, meta.startTime);
  const actualStart = schedule[0]?.start || "10:00 AM";
  const groupSize = meta.friends.length;

  const travellerRows = meta.friends
    .map((f, idx) => {
      const mObj = plan.friendMatches.find((m) => m.name === f.name) || { matched: [], missed: [] };
      let status = "Flexible";
      let statusColor = "#0284c7";
      if (mObj.matched.length && !mObj.missed.length) {
        status = "All Matched";
        statusColor = "#065af3";
      } else if (mObj.matched.length && mObj.missed.length) {
        status = `${mObj.matched.length}/${mObj.matched.length + mObj.missed.length} Matched`;
        statusColor = "#d97706";
      } else if (mObj.missed.length) {
        status = "Missed Pick";
        statusColor = "#eb2026";
      }
      return `
        <tr>
          <td>${idx + 1}</td>
          <td><strong>${escapeHtml(f.name)}</strong></td>
          <td>Rs. ${f.budget}</td>
          <td>${escapeHtml(f.slots.map((s) => s.slice(0, 3)).join(", ") || "None")}</td>
          <td>${escapeHtml(f.mustDo.join(", ") || "Any spot")}</td>
          <td style="color:${statusColor};font-weight:700;">${status}</td>
        </tr>`;
    })
    .join("");

  const timelineRows = schedule
    .map((item, idx) => {
      const price = plan.perStopCosts[idx] === 0 ? "FREE" : `Rs. ${plan.perStopCosts[idx]}`;
      const travelHtml = item.travelNext > 0 ? `<div class="v-travel">Travel: ${item.travelNext} mins</div>` : "";
      return `
        <div class="v-stop">
          <div class="v-num">${idx + 1}</div>
          <div class="v-body">
            <div class="v-time">${item.start} - ${item.end} &nbsp;|&nbsp; ${item.stop.slot.toUpperCase()}</div>
            <div class="v-name">${escapeHtml(item.stop.name)}</div>
            <div class="v-meta">${escapeHtml(item.stop.category)} • ${item.stop.durationHrs} hrs • ${escapeHtml(item.stop.vibe)}</div>
          </div>
          <div class="v-price">${price}</div>
        </div>${travelHtml}`;
    })
    .join("");

  const sharePills = meta.friends
    .map((f) => `<div class="v-share-pill"><span>${escapeHtml(f.name)}</span><strong>Rs. ${plan.totalCost}</strong></div>`)
    .join("");

  const win = window.open("", "_blank", "width=860,height=980");
  if (!win) {
    alert("Please allow pop-ups in your browser to open the printable PDF voucher.");
    return;
  }

  win.document.write(`<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8" />
  <title>BudgetSafar Voucher — ${escapeHtml(meta.city)}</title>
  <style>
    * { box-sizing: border-box; font-family: "Segoe UI", Arial, sans-serif; }
    body { margin: 0; background: #f1f5f9; color: #0f172a; }
    .sheet { max-width: 790px; margin: 18px auto; background: #fff; box-shadow: 0 10px 30px rgba(0,0,0,0.12); border-radius: 10px; overflow: hidden; }
    .banner { background: #0b2545; color: #fff; padding: 26px 32px; border-bottom: 5px solid #008cff; display: flex; justify-content: space-between; align-items: center; }
    .logo { font-size: 22px; font-weight: 800; }
    .logo span { background: #eb2026; font-style: italic; padding: 2px 8px; border-radius: 5px; margin-left: 3px; }
    .badge-right { border: 1px solid #38bdf8; background: #051322; padding: 8px 14px; border-radius: 8px; font-size: 12px; font-weight: 700; }
    .content { padding: 22px 32px; }
    .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px; }
    .kpi { background: #eff6ff; border-top: 4px solid #065af3; border-radius: 8px; padding: 10px 12px; }
    .kpi small { color: #64748b; font-weight: 700; font-size: 10px; letter-spacing: 0.04em; }
    .kpi div { font-size: 19px; font-weight: 800; color: #0b2545; margin-top: 2px; }
    h3 { font-size: 13px; color: #0b2545; letter-spacing: 0.03em; margin: 18px 0 8px 0; }
    table { width: 100%; border-collapse: collapse; font-size: 12px; }
    th { background: #0b2545; color: #fff; text-align: left; padding: 7px 9px; font-size: 11px; }
    td { padding: 7px 9px; border-bottom: 1px solid #e2e8f0; }
    .v-stop { display: flex; align-items: center; gap: 12px; border: 1px solid #dbeafe; border-left: 4px solid #008cff; background: #f8fafc; border-radius: 8px; padding: 10px 14px; }
    .v-num { width: 26px; height: 26px; border-radius: 50%; background: #065af3; color: #fff; font-weight: 800; font-size: 12px; display: flex; align-items: center; justify-content: center; flex: none; }
    .v-body { flex: 1; }
    .v-time { font-size: 10.5px; font-weight: 800; color: #065af3; }
    .v-name { font-size: 14px; font-weight: 800; color: #0b2545; }
    .v-meta { font-size: 11px; color: #64748b; }
    .v-price { border: 1px solid #065af3; background: #eff6ff; color: #065af3; font-weight: 800; font-size: 12px; padding: 4px 10px; border-radius: 6px; }
    .v-travel { margin: 5px 0 5px 46px; display: inline-block; background: #eff6ff; border: 1px dashed #60a5fa; color: #0b2545; font-size: 10.5px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }
    .split-box { background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 10px; padding: 14px 16px; display: grid; grid-template-columns: 1fr 1.25fr; gap: 16px; }
    .share-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; margin-top: 6px; }
    .v-share-pill { background: #fff; border: 1px solid #bfdbfe; border-radius: 6px; padding: 5px 9px; display: flex; justify-content: space-between; font-size: 11.5px; }
    .v-share-pill strong { color: #065af3; }
    .footer { border-top: 1px solid #e2e8f0; margin-top: 20px; padding-top: 10px; display: flex; justify-content: space-between; font-size: 11px; color: #64748b; }
    .print-bar { text-align: center; padding: 12px; }
    .print-bar button { background: #065af3; color: #fff; border: none; border-radius: 999px; padding: 9px 24px; font-weight: 700; cursor: pointer; }
    @media print { .print-bar { display: none; } body { background: #fff; } .sheet { margin: 0; box-shadow: none; } }
  </style>
</head>
<body>
  <div class="print-bar"><button onclick="window.print()">Print / Save as PDF</button></div>
  <div class="sheet">
    <div class="banner">
      <div>
        <div class="logo">Budget<span>Safar</span></div>
        <div style="font-size:20px;font-weight:800;margin-top:6px;">Outing Voucher — ${escapeHtml(heading)}</div>
        <div style="font-size:12px;color:#cbd5e1;margin-top:3px;">${escapeHtml(meta.city)} • ${escapeHtml(meta.vibeTitle)} • ${escapeHtml(meta.tripDate)} • Starts at ${actualStart}</div>
      </div>
      <div class="badge-right">${groupSize} TRAVELLERS • ${plan.stops.length} STOPS</div>
    </div>
    <div class="content">
      <div class="kpis">
        <div class="kpi"><small>COST / PERSON</small><div>Rs. ${plan.totalCost}</div></div>
        <div class="kpi"><small>GROUP TOTAL</small><div>Rs. ${plan.totalCost * groupSize}</div></div>
        <div class="kpi"><small>DURATION</small><div>${plan.totalTimeHrs} hrs</div></div>
        <div class="kpi"><small>SQUAD MATCH</small><div>${plan.happinessPct}%</div></div>
      </div>
      <h3>1. TRAVELLERS &amp; PREFERENCES</h3>
      <table>
        <thead><tr><th>#</th><th>TRAVELLER NAME</th><th>BUDGET</th><th>FREE SLOTS</th><th>MUST-DO PICKS</th><th>STATUS</th></tr></thead>
        <tbody>${travellerRows}</tbody>
      </table>
      <h3>2. DAY ITINERARY TIMELINE</h3>
      ${timelineRows}
      <h3>3. FARE SUMMARY &amp; EQUAL SPLIT</h3>
      <div class="split-box">
        <div style="font-size:12.5px;line-height:1.85;">
          <div style="display:flex;justify-content:space-between;"><span>Activity / Entry Fare</span><strong>Rs. ${plan.activityCost}</strong></div>
          <div style="display:flex;justify-content:space-between;"><span>Travel Fare (${plan.travelMins} mins)</span><strong>Rs. ${plan.travelCost}</strong></div>
          ${plan.discountSaved > 0 ? `<div style="display:flex;justify-content:space-between;color:#065af3;"><span>Group Discount (10% off)</span><strong>-Rs. ${plan.discountSaved}</strong></div>` : ""}
          <hr style="margin:6px 0;border-color:#93c5fd;" />
          <div style="display:flex;justify-content:space-between;font-size:15px;color:#0b2545;"><strong>TOTAL / PERSON</strong><strong style="color:#065af3;">Rs. ${plan.totalCost}</strong></div>
        </div>
        <div>
          <div style="font-size:11px;font-weight:800;color:#0b2545;">EACH TRAVELLER'S SHARE</div>
          <div class="share-grid">${sharePills}</div>
        </div>
      </div>
      <div class="footer">
        <span>BudgetSafar — Conflict-Free Group Trip Voucher</span>
        <span>Date: ${escapeHtml(meta.tripDate)} • Have a great outing!</span>
      </div>
    </div>
  </div>
</body>
</html>`);
  win.document.close();
};

// ---------- Saved Trips (XAMPP MySQL primary + localStorage fallback) ----------
const getAllSavedTrips = () => {
  try {
    return JSON.parse(localStorage.getItem(SAVED_TRIPS_KEY) || "{}");
  } catch {
    return {};
  }
};

const getLocalUserSavedTrips = () => {
  if (!state.currentUser) return [];
  const all = getAllSavedTrips();
  return [...(all[state.currentUser.username] || [])].reverse();
};

const getUserSavedTrips = () => {
  if (!state.currentUser) return [];
  return state.dbOnline ? state.savedTripsCache : getLocalUserSavedTrips();
};

const saveTripForUser = async (plan, meta, rank = 1) => {
  const label = `${meta.city} — Pkg #${rank} (${meta.vibeTitle})`;
  if (state.dbOnline) {
    const res = await apiRequest("trips", {
      method: "POST",
      body: JSON.stringify({
        username: state.currentUser.username,
        label,
        plan,
        meta,
      }),
    });
    if (res.ok) {
      await loadSavedTripsFromDb();
      renderSavedTrips();
      return true;
    }
  }
  const all = getAllSavedTrips();
  const key = state.currentUser.username;
  if (!all[key]) all[key] = [];
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  all[key].push({
    id,
    label,
    savedAt: new Date().toLocaleString(),
    plan,
    meta,
  });
  localStorage.setItem(SAVED_TRIPS_KEY, JSON.stringify(all));
  state.savedTripsCache = getLocalUserSavedTrips();
  renderSavedTrips();
  return false;
};

const deleteSavedTrip = async (id) => {
  if (!confirm("Delete this saved trip?")) return;
  if (state.dbOnline) {
    const res = await apiRequest(
      `trips?username=${encodeURIComponent(state.currentUser.username)}&id=${encodeURIComponent(id)}`,
      { method: "DELETE" }
    );
    if (res.ok) {
      await loadSavedTripsFromDb();
      renderSavedTrips();
      showToast("Saved trip deleted from MySQL!", "dark");
      return;
    }
  }
  const all = getAllSavedTrips();
  const key = state.currentUser.username;
  all[key] = (all[key] || []).filter((t) => t.id !== id);
  localStorage.setItem(SAVED_TRIPS_KEY, JSON.stringify(all));
  state.savedTripsCache = getLocalUserSavedTrips();
  renderSavedTrips();
};

// ---------- Render Functions ----------
const renderPresetMenu = () => {
  const menu = document.getElementById("presetMenu");
  const presets = CITY_DATA[state.city].presets;
  menu.innerHTML = Object.keys(presets)
    .map(
      (pName) => `<li><button class="dropdown-item preset-item" type="button" data-preset="${escapeHtml(pName)}">${escapeHtml(pName)}</button></li>`
    )
    .join("");

  menu.querySelectorAll(".preset-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pName = btn.dataset.preset;
      const list = presets[pName];
      state.friends = list.map((f) => ({ name: f.name, budget: f.budget, slots: [...f.slots], mustDo: [...f.mustDo] }));
      document.getElementById("numFriendsInput").value = state.friends.length;
      document.getElementById("numFriendsVal").textContent = state.friends.length;
      state.lastResult = null;
      state.surprisePlan = null;
      renderTravellersAccordion();
      renderResults();
    });
  });
};

const renderVibes = () => {
  const box = document.getElementById("vibeSelector");
  box.innerHTML = Object.entries(TRIP_VIBES)
    .map(
      ([vName, cfg]) =>
        `<button type="button" class="vibe-pill ${state.vibe === vName ? "active" : ""}" data-vibe="${escapeHtml(vName)}">${cfg.emoji} ${escapeHtml(vName)}</button>`
    )
    .join("");

  box.querySelectorAll(".vibe-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.vibe = btn.dataset.vibe;
      renderVibes();
    });
  });
};

const switchCity = async (cityName, notify = false) => {
  if (!CITY_DATA[cityName] || state.city === cityName) return;
  state.city = cityName;
  state.customStops = [];
  await loadCustomStopsFromDb(cityName);
  state.slotFilter = "All";
  state.spotSearch = "";
  const searchInp = document.getElementById("spotSearchInput");
  if (searchInp) searchInp.value = "";
  const valid = new Set(getActiveStops().map((s) => s.name));
  state.friends.forEach((f) => {
    f.mustDo = f.mustDo.filter((m) => valid.has(m));
  });
  state.lastResult = null;
  state.surprisePlan = null;
  const sel = document.getElementById("citySelect");
  if (sel) sel.value = cityName;
  renderCityExplorer();
  renderPresetMenu();
  renderSlotFilterBar();
  renderDestinations();
  renderTravellersAccordion();
  renderResults();
  if (notify) {
    const meta = CITY_META[cityName];
    showToast(`Switched to ${meta ? meta.emoji + " " : ""}${cityName}!`, "dark");
  }
};

const renderHeroStats = () => {
  const pill = document.getElementById("heroStatsPill");
  if (!pill) return;
  const cityNames = Object.keys(CITY_DATA);
  const totalSpots = cityNames.reduce((acc, c) => acc + CITY_DATA[c].stops.length, 0);
  pill.innerHTML = `<i class="bi bi-shield-check me-1"></i> ${cityNames.length} Cities • ${totalSpots} Spots`;
};

const renderCityExplorer = () => {
  const box = document.getElementById("cityExplorerBar");
  if (!box) return;
  box.innerHTML = Object.keys(CITY_DATA)
    .map((city) => {
      const meta = CITY_META[city] || { emoji: "📍", state: "India", tagline: "" };
      const active = state.city === city ? "active" : "";
      return `
        <button type="button" class="city-chip ${active}" data-city="${escapeHtml(city)}">
          <span class="city-chip-emoji">${meta.emoji}</span>
          <span>
            <div class="city-chip-name">${escapeHtml(city)}</div>
            <div class="city-chip-state">${escapeHtml(meta.state)}</div>
          </span>
        </button>`;
    })
    .join("");

  box.querySelectorAll(".city-chip").forEach((btn) => {
    btn.addEventListener("click", () => switchCity(btn.dataset.city, true));
  });
};

const renderSlotFilterBar = () => {
  const bar = document.getElementById("slotFilterBar");
  if (!bar) return;
  const slots = ["All", ...ALL_SLOTS];
  bar.innerHTML = slots
    .map((s) => `<button type="button" class="slot-filter-btn ${state.slotFilter === s ? "active" : ""}" data-slot="${s}">${s === "All" ? "All Slots" : s}</button>`)
    .join("");
  bar.querySelectorAll(".slot-filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.slotFilter = btn.dataset.slot;
      renderSlotFilterBar();
      renderDestinations();
    });
  });
};

const renderCityDropdown = () => {
  const sel = document.getElementById("citySelect");
  sel.innerHTML = Object.keys(CITY_DATA)
    .map((c) => `<option value="${c}" ${c === state.city ? "selected" : ""}>${c}</option>`)
    .join("");
};

const renderCategoryBar = () => {
  const bar = document.getElementById("categoryFilterBar");
  bar.innerHTML = ALL_CATEGORIES.map((cat) => {
    const checked = state.categories.includes(cat) ? "checked" : "";
    return `<label class="choice-chip"><input type="checkbox" value="${cat}" ${checked} class="cat-check" /> ${cat}</label>`;
  }).join("");

  bar.querySelectorAll(".cat-check").forEach((inp) => {
    inp.addEventListener("change", () => {
      state.categories = [...bar.querySelectorAll(".cat-check:checked")].map((el) => el.value);
    });
  });
};

const renderDestinations = () => {
  document.getElementById("destCityHeading").textContent = state.city;
  const taglineEl = document.getElementById("destCityTagline");
  if (taglineEl) {
    const meta = CITY_META[state.city];
    taglineEl.textContent = meta ? `${meta.emoji} ${meta.state} — ${meta.tagline}` : "";
  }
  const grid = document.getElementById("destinationsGrid");
  const query = state.spotSearch.trim().toLowerCase();
  const stops = getActiveStops().filter((s) => {
    const matchSlot = state.slotFilter === "All" || s.slot === state.slotFilter;
    const matchQuery =
      !query ||
      s.name.toLowerCase().includes(query) ||
      s.category.toLowerCase().includes(query) ||
      (s.vibe && s.vibe.toLowerCase().includes(query));
    return matchSlot && matchQuery;
  });

  if (stops.length === 0) {
    grid.innerHTML = `<div class="text-secondary small py-2" style="grid-column: 1 / -1;"><i class="bi bi-search me-1"></i> No spots match your search or slot filter.</div>`;
    return;
  }

  grid.innerHTML = stops
    .map((s) => {
      const slotCls = s.slot.toLowerCase();
      const priceHtml = s.cost === 0 ? `<span class="price-free">FREE</span>` : `<span class="price-paid">₹${s.cost}</span>`;
      return `
        <article class="spot-card slot-${slotCls}">
          <div>
            <div class="spot-name">${s.emoji} ${escapeHtml(s.name)}</div>
            <div class="spot-meta">
              <span class="spot-slot-pill spot-slot-${slotCls}">${s.slot}</span>
              <span>${s.durationHrs}h</span>
            </div>
            <div class="spot-sub">${escapeHtml(s.vibe || s.category)}</div>
          </div>
          <div class="spot-footer">
            <span class="text-secondary fw-semibold">${escapeHtml(s.category)}</span>
            ${priceHtml}
          </div>
        </article>`;
    })
    .join("");
};

const updateDuplicateWarning = () => {
  const seen = new Set();
  const dups = [];
  state.friends.forEach((f) => {
    const key = f.name.trim().toLowerCase();
    if (key && seen.has(key) && !dups.includes(f.name.trim())) dups.push(f.name.trim());
    seen.add(key);
  });
  const warn = document.getElementById("dupNameWarning");
  if (dups.length > 0) {
    warn.classList.remove("d-none");
    warn.innerHTML = `<i class="bi bi-exclamation-triangle-fill me-1"></i> Duplicate traveller name(s): <strong>${escapeHtml(dups.join(", "))}</strong>. Use unique names so the PDF bill split stays clear.`;
  } else {
    warn.classList.add("d-none");
  }
};

const renderTravellersAccordion = () => {
  const acc = document.getElementById("travellersAccordion");
  const stops = getActiveStops();

  acc.innerHTML = state.friends
    .map((f, idx) => {
      const isOpen = idx === 0;
      const slotChecks = ALL_SLOTS.map((slot) => {
        const chk = f.slots.includes(slot) ? "checked" : "";
        return `<label class="choice-chip"><input type="checkbox" class="f-slot" data-idx="${idx}" value="${slot}" ${chk} /> ${slot}</label>`;
      }).join("");

      const mustChecks = stops
        .map((s) => {
          const chk = f.mustDo.includes(s.name) ? "checked" : "";
          return `<label class="choice-chip"><input type="checkbox" class="f-must" data-idx="${idx}" value="${escapeHtml(s.name)}" ${chk} /> ${s.emoji} ${escapeHtml(s.name)}</label>`;
        })
        .join("");

      return `
        <div class="accordion-item">
          <h2 class="accordion-header">
            <button class="accordion-button ${isOpen ? "" : "collapsed"}" type="button" data-bs-toggle="collapse" data-bs-target="#travBody${idx}">
              <i class="bi bi-person-fill me-2 text-primary"></i>
              <span id="travTitle${idx}">Traveller ${idx + 1}: ${escapeHtml(f.name)}</span>
              <span id="travBudgetPill${idx}" class="badge bg-light text-primary border ms-2">₹${f.budget}</span>
            </button>
          </h2>
          <div id="travBody${idx}" class="accordion-collapse collapse ${isOpen ? "show" : ""}" data-bs-parent="#travellersAccordion">
            <div class="accordion-body">
              <div class="row g-3">
                <div class="col-md-5">
                  <label class="form-label small fw-bold mb-1">Full Name</label>
                  <input type="text" class="form-control form-control-sm f-name mb-2" data-idx="${idx}" value="${escapeHtml(f.name)}" />
                  <label class="form-label small fw-bold mb-1">Max Budget: <span id="fBudTxt${idx}" class="text-primary">₹${f.budget}</span></label>
                  <input type="range" class="form-range f-budget" data-idx="${idx}" min="100" max="2000" step="50" value="${f.budget}" />
                  <label class="form-label small fw-bold mt-2 mb-1">Free Time Slots</label>
                  <div class="must-do-chip-grid">${slotChecks}</div>
                </div>
                <div class="col-md-7">
                  <label class="form-label small fw-bold mb-1">Preferred / Must-Do Stops (${state.city})</label>
                  <div class="must-do-chip-grid">${mustChecks}</div>
                </div>
              </div>
            </div>
          </div>
        </div>`;
    })
    .join("");

  acc.querySelectorAll(".f-name").forEach((inp) => {
    inp.addEventListener("input", () => {
      const i = Number(inp.dataset.idx);
      state.friends[i].name = inp.value.trim() || `Traveller ${i + 1}`;
      document.getElementById(`travTitle${i}`).textContent = `Traveller ${i + 1}: ${state.friends[i].name}`;
      updateDuplicateWarning();
    });
  });

  acc.querySelectorAll(".f-budget").forEach((inp) => {
    inp.addEventListener("input", () => {
      const i = Number(inp.dataset.idx);
      const val = Number(inp.value);
      state.friends[i].budget = val;
      document.getElementById(`fBudTxt${i}`).textContent = `₹${val}`;
      document.getElementById(`travBudgetPill${i}`).textContent = `₹${val}`;
    });
  });

  acc.querySelectorAll(".f-slot").forEach((inp) => {
    inp.addEventListener("change", () => {
      const i = Number(inp.dataset.idx);
      state.friends[i].slots = [...acc.querySelectorAll(`.f-slot[data-idx="${i}"]:checked`)].map((el) => el.value);
    });
  });

  acc.querySelectorAll(".f-must").forEach((inp) => {
    inp.addEventListener("change", () => {
      const i = Number(inp.dataset.idx);
      state.friends[i].mustDo = [...acc.querySelectorAll(`.f-must[data-idx="${i}"]:checked`)].map((el) => el.value);
    });
  });

  updateDuplicateWarning();
};

const renderResults = () => {
  const alertBox = document.getElementById("conflictAlert");
  const sumBox = document.getElementById("summaryBarContainer");
  const surpBox = document.getElementById("surpriseCardContainer");
  const pkgBox = document.getElementById("packagesContainer");

  const res = state.lastResult;
  if (!res) {
    alertBox.className = "d-none";
    sumBox.innerHTML = "";
    surpBox.innerHTML = "";
    pkgBox.innerHTML = "";
    return;
  }

  if (res.error) {
    alertBox.className = "alert alert-danger shadow-sm";
    alertBox.innerHTML = `<strong><i class="bi bi-exclamation-octagon-fill me-1"></i> ${escapeHtml(res.error)}</strong>${res.hint ? `<div class="mt-1 small">${res.hint}</div>` : ""}`;
    sumBox.innerHTML = "";
    surpBox.innerHTML = "";
    pkgBox.innerHTML = "";
    return;
  }

  alertBox.className = "d-none";
  sumBox.innerHTML = `
    <div class="summary-bar">
      <div class="sum-item"><span class="sum-label">CITY</span><span class="sum-value">${res.city}</span></div>
      <div class="sum-item"><span class="sum-label">COMMON SLOTS</span><span class="sum-value">${res.commonSlots.join(", ")}</span></div>
      <div class="sum-item"><span class="sum-label">PACKAGES FOUND</span><span class="sum-value">${res.totalValid} options</span></div>
      <div class="sum-item"><span class="sum-label">AFFORDABLE SPOTS</span><span class="sum-value">${res.affordableCount} / ${res.totalStopsCount}</span></div>
      <div class="sum-item"><span class="sum-label">TRAVELLERS</span><span class="sum-value">${res.friends.length} friends</span></div>
      <div class="sum-item"><span class="sum-label">TRIP DATE</span><span class="sum-value">${res.tripDate}</span></div>
    </div>`;

  if (state.surprisePlan) {
    const sp = state.surprisePlan;
    const spRoute = sp.stops.map((s) => `${s.emoji} ${escapeHtml(s.name)}`).join(" → ");
    surpBox.innerHTML = `
      <div class="card border-primary-subtle shadow-sm mb-3">
        <div class="card-body d-flex flex-wrap justify-content-between align-items-center gap-2 py-2">
          <div><i class="bi bi-shuffle text-primary me-1"></i> <strong>Surprise Package (${res.city}):</strong> ${spRoute} • <strong>₹${sp.totalCost}/person</strong> • ${sp.totalTimeHrs} hrs</div>
          <button id="surprisePdfBtn" class="btn btn-sm btn-primary rounded-pill"><i class="bi bi-printer-fill me-1"></i> PDF Voucher</button>
        </div>
      </div>`;
    document.getElementById("surprisePdfBtn").addEventListener("click", () => {
      openPrintableVoucher(sp, res, "Surprise Package");
    });
  } else {
    surpBox.innerHTML = "";
  }

  const tags = ["TOP PICK", "RECOMMENDED", "VALUE OPTION"];
  pkgBox.innerHTML =
    `<h2 class="section-title mb-3"><i class="bi bi-briefcase-fill text-primary me-1"></i> ${res.city} • ${res.vibeTitle} — Top ${res.plans.length} Packages</h2>` +
    res.plans
      .map((plan, idx) => {
        const schedule = buildSchedule(plan.stops, plan.travelLegs, res.startTime);
        const routeHtml = schedule
          .map((item, sIdx) => {
            const pTxt = plan.perStopCosts[sIdx] === 0 ? "FREE" : `₹${plan.perStopCosts[sIdx]}`;
            const conn = item.travelNext > 0 ? `<span class="leg-connector">── 🚗 ${item.travelNext}m ──</span>` : "";
            return `
              <div class="leg-card">
                <div class="leg-time">${item.start} – ${item.end}</div>
                <div class="leg-name">${item.stop.emoji} ${escapeHtml(item.stop.name)}</div>
                <div class="leg-meta"><strong>${pTxt}</strong> • ${item.stop.category} • ${item.stop.durationHrs} hrs</div>
              </div>${conn}`;
          })
          .join("");

        const matchLine = plan.friendMatches
          .map((m) => {
            if (m.matched.length && !m.missed.length) {
              return `<strong>${escapeHtml(m.name)}</strong>: ${m.matched.length}/${m.matched.length} matched (${escapeHtml(m.matched.join(", "))})`;
            }
            if (m.matched.length && m.missed.length) {
              return `<strong>${escapeHtml(m.name)}</strong>: ${m.matched.length}/${m.matched.length + m.missed.length} matched (${escapeHtml(m.matched.join(", "))})`;
            }
            if (m.missed.length) {
              return `<strong>${escapeHtml(m.name)}</strong>: missed ${escapeHtml(m.missed.join(", "))}`;
            }
            return "";
          })
          .filter(Boolean)
          .join(" &nbsp;•&nbsp; ");

        const inviteMsg = buildWhatsAppInvite(plan, res, idx + 1);
        const budPct = res.groupBudget > 0 ? Math.min(100, Math.round((plan.totalCost / res.groupBudget) * 100)) : 0;
        const meterCls = budPct <= 50 ? "saver" : "";

        return `
          <article class="package-card">
            <div class="pkg-header">
              <div>
                <span class="pkg-tag ${idx === 0 ? "pkg-tag-top" : ""}">${tags[idx] || `OPTION ${idx + 1}`}</span>
                <span class="pkg-title">Package #${idx + 1} — ${res.vibeTitle}</span>
              </div>
              <div class="text-end">
                <div class="pkg-price">₹${plan.totalCost}</div>
                <div class="pkg-price-sub">per person • Group Total ₹${plan.totalCost * res.friends.length}</div>
              </div>
            </div>

            <div class="d-flex flex-wrap gap-2 mb-2">
              <span class="mmt-badge">😊 ${plan.happinessPct}% Squad Match</span>
              <span class="mmt-badge"><i class="bi bi-clock me-1"></i> ${plan.totalTimeHrs} hrs total</span>
              ${plan.discountSaved > 0 ? `<span class="mmt-badge mmt-badge-gold">🎉 Group Discount Saved ₹${plan.discountSaved}/person</span>` : ""}
              ${plan.totalCost === 0 ? `<span class="mmt-badge">🌿 100% Free Package</span>` : ""}
            </div>

            <div class="mb-2">
              <div class="d-flex justify-content-between small text-secondary">
                <span>Budget Used</span>
                <span><strong>₹${plan.totalCost}</strong> / ₹${res.groupBudget} (${budPct}%)</span>
              </div>
              <div class="budget-meter"><div class="budget-meter-fill ${meterCls}" style="width:${budPct}%"></div></div>
            </div>

            <div class="route-strip">${routeHtml}</div>
            ${matchLine ? `<div class="small text-secondary mb-3">${matchLine}</div>` : ""}

            <div class="d-flex flex-wrap gap-2">
              <button class="btn btn-sm btn-primary rounded-pill px-3 pkg-pdf-btn" data-idx="${idx}">
                <i class="bi bi-printer-fill me-1"></i> Download / Print Voucher (PDF)
              </button>
              <button class="btn btn-sm btn-outline-primary rounded-pill px-3 pkg-save-btn" data-idx="${idx}">
                <i class="bi bi-bookmark-plus me-1"></i> Save Trip
              </button>
              <button class="btn btn-sm btn-outline-success rounded-pill px-3" data-bs-toggle="collapse" data-bs-target="#waBox${idx}">
                <i class="bi bi-whatsapp me-1"></i> WhatsApp Invite
              </button>
            </div>

            <div class="collapse mt-2" id="waBox${idx}">
              <pre class="whatsapp-pre" id="waText${idx}">${escapeHtml(inviteMsg)}</pre>
              <button class="btn btn-sm btn-dark rounded-pill copy-wa-btn" data-idx="${idx}">
                <i class="bi bi-clipboard me-1"></i> Copy Message
              </button>
            </div>
          </article>`;
      })
      .join("");

  pkgBox.querySelectorAll(".pkg-pdf-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const i = Number(btn.dataset.idx);
      openPrintableVoucher(res.plans[i], res, `Package #${i + 1}`);
    });
  });

  pkgBox.querySelectorAll(".pkg-save-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const i = Number(btn.dataset.idx);
      const savedToDb = await saveTripForUser(res.plans[i], res, i + 1);
      btn.innerHTML = '<i class="bi bi-check-lg me-1"></i> Saved!';
      btn.disabled = true;
      showToast(
        savedToDb
          ? `Saved ${res.city} Package #${i + 1} to MySQL!`
          : `Saved ${res.city} Package #${i + 1} locally!`,
        "success"
      );
    });
  });

  pkgBox.querySelectorAll(".copy-wa-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const i = Number(btn.dataset.idx);
      const text = document.getElementById(`waText${i}`).textContent;
      try {
        await navigator.clipboard.writeText(text);
        btn.innerHTML = '<i class="bi bi-check2 me-1"></i> Copied!';
        showToast("WhatsApp invite copied to clipboard!", "success");
      } catch {
        alert("Copy failed — please select and copy the message manually.");
      }
    });
  });
};

const renderSavedTrips = () => {
  const list = getUserSavedTrips();
  document.getElementById("savedCountBadge").textContent = list.length;
  const container = document.getElementById("savedTripsContainer");

  if (list.length === 0) {
    container.innerHTML = `
      <div class="col-12">
        <div class="card border-0 shadow-sm"><div class="card-body text-secondary small">
          <i class="bi bi-info-circle me-1"></i> No saved trips yet. Click <strong>Save Trip</strong> on any package card to store it here!
        </div></div>
      </div>`;
    return;
  }

  container.innerHTML = list
    .map(
      (entry) => `
      <div class="col-12 col-md-6 col-lg-4">
        <div class="card h-100 border-0 shadow-sm">
          <div class="card-body d-flex flex-column">
            <h6 class="card-title fw-bold text-dark mb-1">${escapeHtml(entry.label)}</h6>
            <div class="small text-secondary mb-2">
              <i class="bi bi-calendar-event me-1"></i> ${escapeHtml(entry.meta.tripDate)} •
              <strong>₹${entry.plan.totalCost}/person</strong> • ${entry.meta.friends.length} friends
            </div>
            <div class="small text-muted mb-3">
              ${entry.plan.stops.map((s) => `${s.emoji} ${escapeHtml(s.name)}`).join(" → ")}
            </div>
            <div class="mt-auto d-flex gap-2">
              <button class="btn btn-sm btn-primary rounded-pill flex-grow-1 sv-pdf-btn" data-id="${entry.id}">
                <i class="bi bi-printer me-1"></i> PDF
              </button>
              <button class="btn btn-sm btn-outline-danger rounded-pill sv-del-btn" data-id="${entry.id}">
                <i class="bi bi-trash"></i>
              </button>
            </div>
          </div>
        </div>
      </div>`
    )
    .join("");

  container.querySelectorAll(".sv-pdf-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const entry = list.find((t) => t.id === btn.dataset.id);
      if (entry) openPrintableVoucher(entry.plan, entry.meta, entry.label);
    });
  });

  container.querySelectorAll(".sv-del-btn").forEach((btn) => {
    btn.addEventListener("click", () => deleteSavedTrip(btn.dataset.id));
  });
};

const renderAll = () => {
  renderHeroStats();
  renderCityExplorer();
  renderCityDropdown();
  renderPresetMenu();
  renderVibes();
  renderCategoryBar();
  renderSlotFilterBar();
  renderDestinations();
  renderTravellersAccordion();
  renderResults();
  renderSavedTrips();
};

// ---------- Wire Controls on Page Load ----------
const initApp = () => {
  const dateInput = document.getElementById("tripDateInput");
  const today = getTodayISO();
  dateInput.value = today;
  dateInput.min = today;

  setupAuthUI();

  document.getElementById("citySelect").addEventListener("change", (e) => {
    switchCity(e.target.value, true);
  });

  const spotSearchInp = document.getElementById("spotSearchInput");
  if (spotSearchInp) {
    spotSearchInp.addEventListener("input", (e) => {
      state.spotSearch = e.target.value;
      renderDestinations();
    });
  }

  document.getElementById("numFriendsInput").addEventListener("input", (e) => {
    const count = Number(e.target.value);
    document.getElementById("numFriendsVal").textContent = count;
    while (state.friends.length < count) {
      state.friends.push({ name: `Traveller ${state.friends.length + 1}`, budget: 650, slots: [...ALL_SLOTS], mustDo: [] });
    }
    if (state.friends.length > count) state.friends.length = count;
    renderTravellersAccordion();
  });

  document.getElementById("maxStopsInput").addEventListener("input", (e) => {
    document.getElementById("maxStopsVal").textContent = e.target.value;
  });

  document.getElementById("customSpotForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("csName").value.trim();
    const cost = Math.max(0, Number(document.getElementById("csCost").value) || 0);
    const durationHrs = Number(document.getElementById("csDuration").value) || 1.5;
    const slot = document.getElementById("csSlot").value;
    const category = document.getElementById("csCategory").value;
    if (!name) return;
    if (getActiveStops().some((s) => s.name.toLowerCase() === name.toLowerCase())) {
      alert("This destination already exists!");
      return;
    }
    const emojiMap = { Food: "🍽️", Outdoors: "🌿", Entertainment: "🎉", Gaming: "🎮", Culture: "🎨" };
    const newSpot = {
      id: getActiveStops().length,
      name,
      cost,
      durationHrs,
      slot,
      category,
      emoji: emojiMap[category] || "📍",
      vibe: cost === 0 ? "Custom free spot" : `Entry fee ₹${cost}`,
    };

    let savedToDb = false;
    if (state.dbOnline) {
      const res = await apiRequest("stops", {
        method: "POST",
        body: JSON.stringify({
          city: state.city,
          username: state.currentUser ? state.currentUser.username : "",
          ...newSpot,
        }),
      });
      savedToDb = Boolean(res.ok);
    }

    state.customStops.push(newSpot);
    e.target.reset();
    document.getElementById("csDuration").value = "1.5";
    renderDestinations();
    renderTravellersAccordion();
    showToast(
      savedToDb ? `Added "${name}" to ${state.city} (saved in MySQL)!` : `Added "${name}" to ${state.city}!`,
      "success"
    );
  });

  const runSearch = (isSurprise = false) => {
    const res = generateBestPlans();
    state.lastResult = res;
    if (!res.error && isSurprise) {
      const pool = res.allPlans.slice(0, Math.min(15, res.allPlans.length));
      state.surprisePlan = pool[Math.floor(Math.random() * pool.length)];
    } else {
      state.surprisePlan = null;
    }
    renderResults();
    document.getElementById("resultsSection").scrollIntoView({ behavior: "smooth", block: "start" });
  };

  document.getElementById("searchBtn").addEventListener("click", () => runSearch(false));
  document.getElementById("surpriseBtn").addEventListener("click", () => runSearch(true));

  // Check XAMPP MySQL status, then restore session
  checkDbStatus().then(() => {
    const savedSession = localStorage.getItem(SESSION_KEY);
    if (savedSession) {
      try {
        enterApp(JSON.parse(savedSession));
      } catch {
        localStorage.removeItem(SESSION_KEY);
      }
    }
  });
};

document.addEventListener("DOMContentLoaded", initApp);
