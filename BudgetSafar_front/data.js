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

const CITY_META = {
  Ahmedabad: { emoji: "🏛️", state: "Gujarat", tagline: "Stepwells, riverfronts & Manek Chowk nights" },
  Surat: { emoji: "🌊", state: "Gujarat", tagline: "Dumas waves, gaming & street-food vibes" },
  Vadodara: { emoji: "👑", state: "Gujarat", tagline: "Royal palaces, parks & Ratri Bazaar" },
  Mumbai: { emoji: "🌆", state: "Maharashtra", tagline: "Sea breeze, cafés & Colaba buzz" },
  Pune: { emoji: "⛰️", state: "Maharashtra", tagline: "Hill treks, Irani chai & FC Road" },
  Jaipur: { emoji: "🏰", state: "Rajasthan", tagline: "Pink City forts, sunsets & Masala Chowk" },
  Bengaluru: { emoji: "🌳", state: "Karnataka", tagline: "Filter coffee, Cubbon Park & bowling" },
  Delhi: { emoji: "🕌", state: "NCR", tagline: "Mughal heritage, thrift markets & chaat" },
};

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

  Pune: {
    stops: [
      { id: 0, name: "Goodluck Café Bun Maska", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for chai/bun" },
      { id: 1, name: "Parvati Hill Climb", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "⛰️", vibe: "Free scenic morning trek" },
      { id: 2, name: "Shaniwar Wada Fort", cost: 25, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹25/adult (ASI)" },
      { id: 3, name: "Pavillion Mall Cinema", cost: 320, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹320/person" },
      { id: 4, name: "Game Dome Arcade", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🎳", vibe: "Free entry; pay per game" },
      { id: 5, name: "Butterfly Trampoline Park", cost: 550, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹550" },
      { id: 6, name: "Vaishali South Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for order" },
      { id: 7, name: "FC Road Street Food", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free walk-in college food hub" },
      { id: 8, name: "Vetal Tekdi Sunset", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free panoramic sunset point" },
      { id: 9, name: "Tulshibaug Market Walk", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry shopping street" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Goodluck Café Bun Maska", "FC Road Street Food"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Vetal Tekdi Sunset", "Game Dome Arcade"] },
        { name: "Kabir", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Butterfly Trampoline Park", "FC Road Street Food"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Vetal Tekdi Sunset", "Tulshibaug Market Walk"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Parvati Hill Climb"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Vetal Tekdi Sunset"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["FC Road Street Food"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Shaniwar Wada Fort", "Game Dome Arcade"] },
        { name: "Siddharth", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Pavillion Mall Cinema", "FC Road Street Food"] },
        { name: "Priya", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Vetal Tekdi Sunset", "Butterfly Trampoline Park"] },
      ],
    },
  },

  Jaipur: {
    stops: [
      { id: 0, name: "Tapri Central Chai", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for chai/snacks" },
      { id: 1, name: "Nahargarh Fort Walk", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌄", vibe: "Free ridge view morning walk" },
      { id: 2, name: "Hawa Mahal Heritage", cost: 50, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹50/Indian adult" },
      { id: 3, name: "WTP Mall Cinema", cost: 300, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹300/person" },
      { id: 4, name: "Puno Arcade Lounge", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🕹️", vibe: "Free entry; pay per game" },
      { id: 5, name: "Puno Trampoline Park", cost: 600, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹600" },
      { id: 6, name: "Laxmi Mishtan Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for thali" },
      { id: 7, name: "Masala Chowk Food", cost: 10, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Entry fee ₹10/person" },
      { id: 8, name: "Jal Mahal Sunset", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free lakeside promenade view" },
      { id: 9, name: "Bapu Bazaar Stroll", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry Pink City market" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Tapri Central Chai", "Masala Chowk Food"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Jal Mahal Sunset", "Puno Arcade Lounge"] },
        { name: "Kabir", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Puno Trampoline Park", "Masala Chowk Food"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Jal Mahal Sunset", "Bapu Bazaar Stroll"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Nahargarh Fort Walk"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Jal Mahal Sunset"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Masala Chowk Food"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Hawa Mahal Heritage", "Puno Arcade Lounge"] },
        { name: "Siddharth", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["WTP Mall Cinema", "Masala Chowk Food"] },
        { name: "Priya", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Jal Mahal Sunset", "Puno Trampoline Park"] },
      ],
    },
  },

  Bengaluru: {
    stops: [
      { id: 0, name: "Filter Coffee & Dosa", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for order" },
      { id: 1, name: "Cubbon Park Stroll", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌳", vibe: "Free lush city park walk" },
      { id: 2, name: "Bangalore Palace", cost: 240, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ~₹240/Indian adult" },
      { id: 3, name: "Orion Mall PVR IMAX", cost: 360, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹360/person" },
      { id: 4, name: "Amoeba Bowling Arena", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🎳", vibe: "Free entry; pay per game" },
      { id: 5, name: "SkyJumper Trampoline", cost: 650, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹650" },
      { id: 6, name: "Indiranagar Café Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍕", vibe: "Free entry; pay for order" },
      { id: 7, name: "VV Puram Food Street", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free entry street food lane" },
      { id: 8, name: "Sankey Tank Sunset", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free peaceful lakeside walk" },
      { id: 9, name: "Commercial Street Walk", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry vibrant market" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Filter Coffee & Dosa", "VV Puram Food Street"] },
        { name: "Diya", budget: 700, slots: ["Afternoon", "Evening"], mustDo: ["Sankey Tank Sunset", "Amoeba Bowling Arena"] },
        { name: "Kabir", budget: 850, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["SkyJumper Trampoline", "VV Puram Food Street"] },
        { name: "Meera", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Sankey Tank Sunset", "Commercial Street Walk"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Cubbon Park Stroll"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sankey Tank Sunset"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["VV Puram Food Street"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Bangalore Palace", "Amoeba Bowling Arena"] },
        { name: "Siddharth", budget: 950, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Orion Mall PVR IMAX", "VV Puram Food Street"] },
        { name: "Priya", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Sankey Tank Sunset", "Indiranagar Café Lunch"] },
      ],
    },
  },

  Delhi: {
    stops: [
      { id: 0, name: "CP Morning Chai Point", cost: 0, durationHrs: 1.0, slot: "Morning", category: "Food", emoji: "☕", vibe: "Free entry; pay for chai/snacks" },
      { id: 1, name: "Lodhi Garden Walk", cost: 0, durationHrs: 1.5, slot: "Morning", category: "Outdoors", emoji: "🌳", vibe: "Free heritage park & lawns" },
      { id: 2, name: "Humayun's Tomb", cost: 35, durationHrs: 2.0, slot: "Morning", category: "Culture", emoji: "🏰", vibe: "Entry fee ₹35/Indian adult" },
      { id: 3, name: "Select Citywalk PVR", cost: 350, durationHrs: 2.5, slot: "Afternoon", category: "Entertainment", emoji: "🎬", vibe: "Movie ticket ~₹350/person" },
      { id: 4, name: "Timezone Arcade Delhi", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🕹️", vibe: "Free entry; pay per game" },
      { id: 5, name: "SkyJumper Rohini", cost: 600, durationHrs: 1.5, slot: "Afternoon", category: "Gaming", emoji: "🤸", vibe: "1-hr jump ticket ~₹600" },
      { id: 6, name: "Connaught Café Lunch", cost: 0, durationHrs: 1.5, slot: "Afternoon", category: "Food", emoji: "🍛", vibe: "Free entry; pay for order" },
      { id: 7, name: "Chandni Chowk Feast", cost: 0, durationHrs: 2.0, slot: "Evening", category: "Food", emoji: "🌮", vibe: "Free entry iconic food street" },
      { id: 8, name: "Hauz Khas Lake Sunset", cost: 0, durationHrs: 1.0, slot: "Evening", category: "Outdoors", emoji: "🌇", vibe: "Free lakeside deer-park walk" },
      { id: 9, name: "Sarojini Nagar Market", cost: 0, durationHrs: 1.5, slot: "Evening", category: "Culture", emoji: "🛍️", vibe: "Free entry thrift shopping" },
    ],
    presets: {
      "🎓 College Squad (4 Friends)": [
        { name: "Aarav", budget: 750, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["CP Morning Chai Point", "Chandni Chowk Feast"] },
        { name: "Diya", budget: 650, slots: ["Afternoon", "Evening"], mustDo: ["Hauz Khas Lake Sunset", "Timezone Arcade Delhi"] },
        { name: "Kabir", budget: 800, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["SkyJumper Rohini", "Chandni Chowk Feast"] },
        { name: "Meera", budget: 600, slots: ["Afternoon", "Evening"], mustDo: ["Hauz Khas Lake Sunset", "Sarojini Nagar Market"] },
      ],
      "💸 Budget Hangout (₹350 Max)": [
        { name: "Rohan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Lodhi Garden Walk"] },
        { name: "Neha", budget: 400, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Hauz Khas Lake Sunset"] },
        { name: "Vihaan", budget: 350, slots: ["Morning", "Evening"], mustDo: ["Chandni Chowk Feast"] },
      ],
      "⚡ Weekend Fun (3 Friends)": [
        { name: "Ananya", budget: 1000, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Humayun's Tomb", "Timezone Arcade Delhi"] },
        { name: "Siddharth", budget: 950, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Select Citywalk PVR", "Chandni Chowk Feast"] },
        { name: "Priya", budget: 900, slots: ["Morning", "Afternoon", "Evening"], mustDo: ["Hauz Khas Lake Sunset", "Connaught Café Lunch"] },
      ],
    },
  },
};
