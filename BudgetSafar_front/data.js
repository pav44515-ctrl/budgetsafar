// =============================================================
// BudgetSafar — Cities, Destinations (Entry-Fee-Only) & Matrix
// Matches the Python backend data.py with ES6 const objects.
// =============================================================

const ALL_SLOTS = ["Morning", "Afternoon", "Evening"];
const ALL_CATEGORIES = ["Culture", "Entertainment", "Food", "Gaming", "Outdoors"];

const SLOT_ORDER = { Morning: 0, Afternoon: 1, Evening: 2 };
const SLOT_MIN_START = { Morning: 9 * 60, Afternoon: 12 * 60 + 30, Evening: 17 * 60 };

const TRIP_VIBES = {
  Balanced: { emoji: "⚖️", title: "Balanced Squad Day", preferredCategories: [] },
  "Foodie Trail": { emoji: "🍕", title: "Ultimate Foodie Trail", preferredCategories: ["Food"] },
  "Fun & Gaming": { emoji: "🎮", title: "Squad Arcade & Fun Day", preferredCategories: ["Gaming", "Entertainment"] },
  "Chill & Scenic": { emoji: "🌿", title: "Chill Sunset Hangout", preferredCategories: ["Outdoors", "Culture"] },
  "Ultra Saver": { emoji: "💸", title: "Pocket-Friendly Outing", preferredCategories: [] },
};

// Base 10x10 travel time matrix (minutes)
const TRAVEL_TIME_MATRIX = [
  [0, 12, 18, 20, 25, 22, 15, 28, 20, 24],
  [12, 0, 14, 15, 22, 18, 16, 25, 15, 22],
  [18, 14, 0, 16, 20, 15, 18, 22, 19, 20],
  [20, 15, 16, 0, 12, 10, 8, 18, 24, 16],
  [25, 22, 20, 12, 0, 8, 14, 16, 28, 18],
  [22, 18, 15, 10, 8, 0, 12, 15, 25, 14],
  [15, 16, 18, 8, 14, 12, 0, 14, 20, 12],
  [28, 25, 22, 18, 16, 15, 14, 0, 10, 8],
  [20, 15, 19, 24, 28, 25, 20, 10, 0, 12],
  [24, 22, 20, 16, 18, 14, 12, 8, 12, 0],
];

// Price = mandatory entry / session ticket fee ONLY. Free walk-in spots = 0.
const CITY_DATA = {
  Ahmedabad: {
    stops: [
      { id: 0, name: "Sindhu Bhavan Chai", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for chai/snacks" },
      { id: 1, name: "Sabarmati Riverfront", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌊", vibe: "Free promenade & squad photos" },
      { id: 2, name: "Adalaj Stepwell", cost: 25, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹25/adult (cash)" },
      { id: 3, name: "Science City IMAX", cost: 50, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Base entry fee ₹50/person" },
      { id: 4, name: "Go-Karting Track", cost: 500, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🏎️", vibe: "Track ticket ~₹500/session" },
      { id: 5, name: "Shott Trampoline Park", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "Free entry; pay per game" },
      { id: 6, name: "Gordhan Thal Lounge", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for thali" },
      { id: 7, name: "Manek Chowk Night Food", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free entry; pay for street food" },
      { id: 8, name: "Kankaria Sunset Walk", cost: 25, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Entry fee ₹25/adult" },
      { id: 9, name: "Law Garden Night Bazaar", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry street market" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sindhu Bhavan Chai", "Manek Chowk Night Food"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Kankaria Sunset Walk", "Go-Karting Track"] },
        { name: "Kabir", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Shott Trampoline Park", "Manek Chowk Night Food"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Kankaria Sunset Walk", "Law Garden Night Bazaar"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Sabarmati Riverfront"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Kankaria Sunset Walk"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Manek Chowk Night Food"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sindhu Bhavan Chai", "Go-Karting Track"] },
        { name: "Siddharth", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Science City IMAX", "Manek Chowk Night Food"] },
        { name: "Priya", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Kankaria Sunset Walk", "Shott Trampoline Park"] },
      ],
    },
  },

  Surat: {
    stops: [
      { id: 0, name: "Ghari & Chai Point", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for food" },
      { id: 1, name: "Dumas Beach Walk", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌊", vibe: "Free public beach stroll" },
      { id: 2, name: "Surat Castle Heritage", cost: 100, durationHrs: 1.5, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹100/adult" },
      { id: 3, name: "VR Mall Cinema", cost: 300, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹300/person" },
      { id: 4, name: "Black Bunny Gaming", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🎳", vibe: "Free entry; pay per game" },
      { id: 5, name: "Rebounce Trampoline", cost: 550, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket from ₹550" },
      { id: 6, name: "Sasumaa Thali Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for thali" },
      { id: 7, name: "Gopi Talav Food Street", cost: 20, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Entry fee ₹20 weekday" },
      { id: 8, name: "Tapi Riverfront Sunset", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free sunset promenade" },
      { id: 9, name: "Chauta Bazaar Stroll", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry evening market" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Ghari & Chai Point", "Gopi Talav Food Street"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Tapi Riverfront Sunset", "Black Bunny Gaming"] },
        { name: "Kabir", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Rebounce Trampoline", "Gopi Talav Food Street"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Tapi Riverfront Sunset", "Chauta Bazaar Stroll"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Dumas Beach Walk"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Tapi Riverfront Sunset"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Gopi Talav Food Street"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Ghari & Chai Point", "Black Bunny Gaming"] },
        { name: "Siddharth", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["VR Mall Cinema", "Gopi Talav Food Street"] },
        { name: "Priya", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Tapi Riverfront Sunset", "Rebounce Trampoline"] },
      ],
    },
  },

  Vadodara: {
    stops: [
      { id: 0, name: "Alkapuri Breakfast Café", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for order" },
      { id: 1, name: "Sayaji Baug Morning Walk", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌳", vibe: "Free park entry (zoo extra)" },
      { id: 2, name: "Laxmi Vilas Palace", cost: 200, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹200+ (audio guide)" },
      { id: 3, name: "Inorbit Mall Cinema", cost: 300, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹300/person" },
      { id: 4, name: "Timezone Arcade", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🕹️", vibe: "Free entry; pay per game" },
      { id: 5, name: "Jump On Trampoline", cost: 480, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹480" },
      { id: 6, name: "Mandap Thali Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for thali" },
      { id: 7, name: "Ratri Bazaar Feast", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free entry night food market" },
      { id: 8, name: "Sursagar Lakefront", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free evening lakefront walk" },
      { id: 9, name: "Mandvi Night Market", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry historic market" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Alkapuri Breakfast Café", "Ratri Bazaar Feast"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Sursagar Lakefront", "Timezone Arcade"] },
        { name: "Kabir", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Jump On Trampoline", "Ratri Bazaar Feast"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Sursagar Lakefront", "Mandvi Night Market"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Sayaji Baug Morning Walk"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sursagar Lakefront"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Ratri Bazaar Feast"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Laxmi Vilas Palace", "Timezone Arcade"] },
        { name: "Siddharth", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Inorbit Mall Cinema", "Ratri Bazaar Feast"] },
        { name: "Priya", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sursagar Lakefront", "Jump On Trampoline"] },
      ],
    },
  },

  Mumbai: {
    stops: [
      { id: 0, name: "Irani Chai & Bun Maska", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for order" },
      { id: 1, name: "Marine Drive Morning Walk", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌊", vibe: "Free promenade & sea breeze" },
      { id: 2, name: "Gateway & Colaba Walk", cost: 0, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Free landmark (ferry extra)" },
      { id: 3, name: "Phoenix Palladium Cinema", cost: 380, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹380/person" },
      { id: 4, name: "Smaaash Gaming Arena", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🎳", vibe: "Free entry; pay per game" },
      { id: 5, name: "Bounce Trampoline Park", cost: 900, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹899+" },
      { id: 6, name: "Bandra Café Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍕", vibe: "Free entry; pay for order" },
      { id: 7, name: "Juhu Chowpatty Snacks", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free beach entry; food optional" },
      { id: 8, name: "Bandstand Sunset Point", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free golden-hour sunset point" },
      { id: 9, name: "Colaba Causeway Market", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry street shopping" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Irani Chai & Bun Maska", "Juhu Chowpatty Snacks"] },
        { name: "Diya", budget: 700, slots: ["Afternoon", "Evening"], mustDo: ["Bandstand Sunset Point", "Smaaash Gaming Arena"] },
        { name: "Kabir", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Bounce Trampoline Park", "Juhu Chowpatty Snacks"] },
        { name: "Meera", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Bandstand Sunset Point", "Colaba Causeway Market"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Marine Drive Morning Walk"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Bandstand Sunset Point"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Juhu Chowpatty Snacks"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Irani Chai & Bun Maska", "Smaaash Gaming Arena"] },
        { name: "Siddharth", budget: 950, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Phoenix Palladium Cinema", "Juhu Chowpatty Snacks"] },
        { name: "Priya", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Bandstand Sunset Point", "Bandra Café Lunch"] },
      ],
    },
  },
};
