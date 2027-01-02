import numpy as np
from models import Stop, FreeStop

# Base 10x10 travel time matrix (minutes)
TRAVEL_TIME_MATRIX = np.array([
    # 0   1   2   3   4   5   6   7   8   9
    [ 0, 12, 18, 20, 25, 22, 15, 28, 20, 24],
    [12,  0, 14, 15, 22, 18, 16, 25, 15, 22],
    [18, 14,  0, 16, 20, 15, 18, 22, 19, 20],
    [20, 15, 16,  0, 12, 10,  8, 18, 24, 16],
    [25, 22, 20, 12,  0,  8, 14, 16, 28, 18],
    [22, 18, 15, 10,  8,  0, 12, 15, 25, 14],
    [15, 16, 18,  8, 14, 12,  0, 14, 20, 12],
    [28, 25, 22, 18, 16, 15, 14,  0, 10,  8],
    [20, 15, 19, 24, 28, 25, 20, 10,  0, 12],
    [24, 22, 20, 16, 18, 14, 12,  8, 12,  0],
], dtype=int)


# City-wise famous outing destinations (Morning / Afternoon / Evening)
CITY_DATA = {
    "Ahmedabad": {
        "stops": [
            FreeStop(0, "Sindhu Bhavan Chai", 1.0, "Morning", "Food", "☕", 4.5, "Free entry; pay for chai/snacks"),
            FreeStop(1, "Sabarmati Riverfront", 1.5, "Morning", "Outdoors", "🌊", 4.7, "Free promenade & squad photos"),
            Stop(2, "Adalaj Stepwell", 25, 2.0, "Morning", "Culture", "🏰", 4.6, "Entry fee ₹25/adult (cash)"),
            Stop(3, "Science City IMAX", 50, 2.5, "Afternoon", "Entertainment", "🎬", 4.6, "Base entry fee ₹50/person"),
            Stop(4, "Go-Karting Track", 500, 1.5, "Afternoon", "Gaming", "🏎️", 4.7, "Track ticket ~₹500/session"),
            FreeStop(5, "Shott Trampoline Park", 1.5, "Afternoon", "Gaming", "🤸", 4.5, "Free entry; pay per game"),
            FreeStop(6, "Gordhan Thal Lounge", 1.5, "Afternoon", "Food", "🍛", 4.5, "Free entry; pay for thali"),
            FreeStop(7, "Manek Chowk Night Food", 2.0, "Evening", "Food", "🌮", 4.8, "Free entry; pay for street food"),
            Stop(8, "Kankaria Sunset Walk", 25, 1.0, "Evening", "Outdoors", "🌇", 4.7, "Entry fee ₹25/adult"),
            FreeStop(9, "Law Garden Night Bazaar", 1.5, "Evening", "Culture", "🛍️", 4.5, "Free entry street market"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sindhu Bhavan Chai", "Manek Chowk Night Food"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Kankaria Sunset Walk", "Go-Karting Track"]},
                {"name": "Kabir", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Shott Trampoline Park", "Manek Chowk Night Food"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Kankaria Sunset Walk", "Law Garden Night Bazaar"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Sabarmati Riverfront"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Kankaria Sunset Walk"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Manek Chowk Night Food"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sindhu Bhavan Chai", "Go-Karting Track"]},
                {"name": "Siddharth", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Science City IMAX", "Manek Chowk Night Food"]},
                {"name": "Priya", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Kankaria Sunset Walk", "Shott Trampoline Park"]},
            ],
        },
    },
    "Surat": {
        "stops": [
            FreeStop(0, "Ghari & Chai Point", 1.0, "Morning", "Food", "☕", 4.5, "Free entry; pay for food"),
            FreeStop(1, "Dumas Beach Walk", 1.5, "Morning", "Outdoors", "🌊", 4.6, "Free public beach stroll"),
            Stop(2, "Surat Castle Heritage", 100, 1.5, "Morning", "Culture", "🏰", 4.4, "Entry fee ₹100/adult"),
            Stop(3, "VR Mall Cinema", 300, 2.5, "Afternoon", "Entertainment", "🎬", 4.6, "Movie ticket ~₹300/person"),
            FreeStop(4, "Black Bunny Gaming", 1.5, "Afternoon", "Gaming", "🎳", 4.6, "Free entry; pay per game"),
            Stop(5, "Rebounce Trampoline", 550, 1.5, "Afternoon", "Gaming", "🤸", 4.5, "1-hr jump ticket from ₹550"),
            FreeStop(6, "Sasumaa Thali Lunch", 1.5, "Afternoon", "Food", "🍛", 4.5, "Free entry; pay for thali"),
            Stop(7, "Gopi Talav Food Street", 20, 2.0, "Evening", "Food", "🌮", 4.7, "Entry fee ₹20 weekday"),
            FreeStop(8, "Tapi Riverfront Sunset", 1.0, "Evening", "Outdoors", "🌇", 4.6, "Free sunset promenade"),
            FreeStop(9, "Chauta Bazaar Stroll", 1.5, "Evening", "Culture", "🛍️", 4.4, "Free entry evening market"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Ghari & Chai Point", "Gopi Talav Food Street"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Tapi Riverfront Sunset", "Black Bunny Gaming"]},
                {"name": "Kabir", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Rebounce Trampoline", "Gopi Talav Food Street"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Tapi Riverfront Sunset", "Chauta Bazaar Stroll"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Dumas Beach Walk"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Tapi Riverfront Sunset"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Gopi Talav Food Street"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Ghari & Chai Point", "Black Bunny Gaming"]},
                {"name": "Siddharth", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["VR Mall Cinema", "Gopi Talav Food Street"]},
                {"name": "Priya", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Tapi Riverfront Sunset", "Rebounce Trampoline"]},
            ],
        },
    },
    "Vadodara": {
        "stops": [
            FreeStop(0, "Alkapuri Breakfast Café", 1.0, "Morning", "Food", "☕", 4.5, "Free entry; pay for order"),
            FreeStop(1, "Sayaji Baug Morning Walk", 1.5, "Morning", "Outdoors", "🌳", 4.7, "Free park entry (zoo extra)"),
            Stop(2, "Laxmi Vilas Palace", 200, 2.0, "Morning", "Culture", "🏰", 4.8, "Entry fee ₹200+ (audio guide)"),
            Stop(3, "Inorbit Mall Cinema", 300, 2.5, "Afternoon", "Entertainment", "🎬", 4.5, "Movie ticket ~₹300/person"),
            FreeStop(4, "Timezone Arcade", 1.5, "Afternoon", "Gaming", "🕹️", 4.6, "Free entry; pay per game"),
            Stop(5, "Jump On Trampoline", 480, 1.5, "Afternoon", "Gaming", "🤸", 4.4, "1-hr jump ticket ~₹480"),
            FreeStop(6, "Mandap Thali Lunch", 1.5, "Afternoon", "Food", "🍛", 4.6, "Free entry; pay for thali"),
            FreeStop(7, "Ratri Bazaar Feast", 2.0, "Evening", "Food", "🌮", 4.8, "Free entry night food market"),
            FreeStop(8, "Sursagar Lakefront", 1.0, "Evening", "Outdoors", "🌇", 4.7, "Free evening lakefront walk"),
            FreeStop(9, "Mandvi Night Market", 1.5, "Evening", "Culture", "🛍️", 4.4, "Free entry historic market"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Alkapuri Breakfast Café", "Ratri Bazaar Feast"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Sursagar Lakefront", "Timezone Arcade"]},
                {"name": "Kabir", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Jump On Trampoline", "Ratri Bazaar Feast"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Sursagar Lakefront", "Mandvi Night Market"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Sayaji Baug Morning Walk"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sursagar Lakefront"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Ratri Bazaar Feast"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Laxmi Vilas Palace", "Timezone Arcade"]},
                {"name": "Siddharth", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Inorbit Mall Cinema", "Ratri Bazaar Feast"]},
                {"name": "Priya", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sursagar Lakefront", "Jump On Trampoline"]},
            ],
        },
    },
    "Mumbai": {
        "stops": [
            FreeStop(0, "Irani Chai & Bun Maska", 1.0, "Morning", "Food", "☕", 4.7, "Free entry; pay for order"),
            FreeStop(1, "Marine Drive Morning Walk", 1.5, "Morning", "Outdoors", "🌊", 4.9, "Free promenade & sea breeze"),
            FreeStop(2, "Gateway & Colaba Walk", 2.0, "Morning", "Culture", "🏰", 4.7, "Free landmark (ferry extra)"),
            Stop(3, "Phoenix Palladium Cinema", 380, 2.5, "Afternoon", "Entertainment", "🎬", 4.6, "Movie ticket ~₹380/person"),
            FreeStop(4, "Smaaash Gaming Arena", 1.5, "Afternoon", "Gaming", "🎳", 4.7, "Free entry; pay per game"),
            Stop(5, "Bounce Trampoline Park", 900, 1.5, "Afternoon", "Gaming", "🤸", 4.5, "1-hr jump ticket ~₹899+"),
            FreeStop(6, "Bandra Café Lunch", 1.5, "Afternoon", "Food", "🍕", 4.6, "Free entry; pay for order"),
            FreeStop(7, "Juhu Chowpatty Snacks", 2.0, "Evening", "Food", "🌮", 4.8, "Free beach entry; food optional"),
            FreeStop(8, "Bandstand Sunset Point", 1.0, "Evening", "Outdoors", "🌇", 4.8, "Free golden-hour sunset point"),
            FreeStop(9, "Colaba Causeway Market", 1.5, "Evening", "Culture", "🛍️", 4.6, "Free entry street shopping"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Irani Chai & Bun Maska", "Juhu Chowpatty Snacks"]},
                {"name": "Diya", "budget": 700, "slots": ["Afternoon", "Evening"], "must_do": ["Bandstand Sunset Point", "Smaaash Gaming Arena"]},
                {"name": "Kabir", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Bounce Trampoline Park", "Juhu Chowpatty Snacks"]},
                {"name": "Meera", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Bandstand Sunset Point", "Colaba Causeway Market"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Marine Drive Morning Walk"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Bandstand Sunset Point"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Juhu Chowpatty Snacks"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Irani Chai & Bun Maska", "Smaaash Gaming Arena"]},
                {"name": "Siddharth", "budget": 950, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Phoenix Palladium Cinema", "Juhu Chowpatty Snacks"]},
                {"name": "Priya", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Bandstand Sunset Point", "Bandra Café Lunch"]},
            ],
        },
    },
    "Pune": {
        "stops": [
            FreeStop(0, "Goodluck Café Bun Maska", 1.0, "Morning", "Food", "☕", 4.7, "Free entry; pay for chai/bun"),
            FreeStop(1, "Parvati Hill Climb", 1.5, "Morning", "Outdoors", "⛰️", 4.7, "Free scenic morning trek"),
            Stop(2, "Shaniwar Wada Fort", 25, 2.0, "Morning", "Culture", "🏰", 4.5, "Entry fee ₹25/adult (ASI)"),
            Stop(3, "Pavillion Mall Cinema", 320, 2.5, "Afternoon", "Entertainment", "🎬", 4.6, "Movie ticket ~₹320/person"),
            FreeStop(4, "Game Dome Arcade", 1.5, "Afternoon", "Gaming", "🎳", 4.5, "Free entry; pay per game"),
            Stop(5, "Butterfly Trampoline Park", 550, 1.5, "Afternoon", "Gaming", "🤸", 4.6, "1-hr jump ticket ~₹550"),
            FreeStop(6, "Vaishali South Lunch", 1.5, "Afternoon", "Food", "🍛", 4.7, "Free entry; pay for order"),
            FreeStop(7, "FC Road Street Food", 2.0, "Evening", "Food", "🌮", 4.8, "Free walk-in college food hub"),
            FreeStop(8, "Vetal Tekdi Sunset", 1.0, "Evening", "Outdoors", "🌇", 4.8, "Free panoramic sunset point"),
            FreeStop(9, "Tulshibaug Market Walk", 1.5, "Evening", "Culture", "🛍️", 4.5, "Free entry shopping street"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Goodluck Café Bun Maska", "FC Road Street Food"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Vetal Tekdi Sunset", "Game Dome Arcade"]},
                {"name": "Kabir", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Butterfly Trampoline Park", "FC Road Street Food"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Vetal Tekdi Sunset", "Tulshibaug Market Walk"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Parvati Hill Climb"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Vetal Tekdi Sunset"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["FC Road Street Food"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Shaniwar Wada Fort", "Game Dome Arcade"]},
                {"name": "Siddharth", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Pavillion Mall Cinema", "FC Road Street Food"]},
                {"name": "Priya", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Vetal Tekdi Sunset", "Butterfly Trampoline Park"]},
            ],
        },
    },
    "Jaipur": {
        "stops": [
            FreeStop(0, "Tapri Central Chai", 1.0, "Morning", "Food", "☕", 4.7, "Free entry; pay for chai/snacks"),
            FreeStop(1, "Nahargarh Fort Walk", 1.5, "Morning", "Outdoors", "🌄", 4.8, "Free ridge view morning walk"),
            Stop(2, "Hawa Mahal Heritage", 50, 2.0, "Morning", "Culture", "🏰", 4.8, "Entry fee ₹50/Indian adult"),
            Stop(3, "WTP Mall Cinema", 300, 2.5, "Afternoon", "Entertainment", "🎬", 4.6, "Movie ticket ~₹300/person"),
            FreeStop(4, "Puno Arcade Lounge", 1.5, "Afternoon", "Gaming", "🕹️", 4.5, "Free entry; pay per game"),
            Stop(5, "Puno Trampoline Park", 600, 1.5, "Afternoon", "Gaming", "🤸", 4.6, "1-hr jump ticket ~₹600"),
            FreeStop(6, "Laxmi Mishtan Lunch", 1.5, "Afternoon", "Food", "🍛", 4.6, "Free entry; pay for thali"),
            Stop(7, "Masala Chowk Food", 10, 2.0, "Evening", "Food", "🌮", 4.8, "Entry fee ₹10/person"),
            FreeStop(8, "Jal Mahal Sunset", 1.0, "Evening", "Outdoors", "🌇", 4.7, "Free lakeside promenade view"),
            FreeStop(9, "Bapu Bazaar Stroll", 1.5, "Evening", "Culture", "🛍️", 4.6, "Free entry Pink City market"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Tapri Central Chai", "Masala Chowk Food"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Jal Mahal Sunset", "Puno Arcade Lounge"]},
                {"name": "Kabir", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Puno Trampoline Park", "Masala Chowk Food"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Jal Mahal Sunset", "Bapu Bazaar Stroll"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Nahargarh Fort Walk"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Jal Mahal Sunset"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Masala Chowk Food"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Hawa Mahal Heritage", "Puno Arcade Lounge"]},
                {"name": "Siddharth", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["WTP Mall Cinema", "Masala Chowk Food"]},
                {"name": "Priya", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Jal Mahal Sunset", "Puno Trampoline Park"]},
            ],
        },
    },
    "Bengaluru": {
        "stops": [
            FreeStop(0, "Filter Coffee & Dosa", 1.0, "Morning", "Food", "☕", 4.8, "Free entry; pay for order"),
            FreeStop(1, "Cubbon Park Stroll", 1.5, "Morning", "Outdoors", "🌳", 4.9, "Free lush city park walk"),
            Stop(2, "Bangalore Palace", 240, 2.0, "Morning", "Culture", "🏰", 4.5, "Entry fee ~₹240/Indian adult"),
            Stop(3, "Orion Mall PVR IMAX", 360, 2.5, "Afternoon", "Entertainment", "🎬", 4.7, "Movie ticket ~₹360/person"),
            FreeStop(4, "Amoeba Bowling Arena", 1.5, "Afternoon", "Gaming", "🎳", 4.6, "Free entry; pay per game"),
            Stop(5, "SkyJumper Trampoline", 650, 1.5, "Afternoon", "Gaming", "🤸", 4.6, "1-hr jump ticket ~₹650"),
            FreeStop(6, "Indiranagar Café Lunch", 1.5, "Afternoon", "Food", "🍕", 4.7, "Free entry; pay for order"),
            FreeStop(7, "VV Puram Food Street", 2.0, "Evening", "Food", "🌮", 4.8, "Free entry street food lane"),
            FreeStop(8, "Sankey Tank Sunset", 1.0, "Evening", "Outdoors", "🌇", 4.7, "Free peaceful lakeside walk"),
            FreeStop(9, "Commercial Street Walk", 1.5, "Evening", "Culture", "🛍️", 4.6, "Free entry vibrant market"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Filter Coffee & Dosa", "VV Puram Food Street"]},
                {"name": "Diya", "budget": 700, "slots": ["Afternoon", "Evening"], "must_do": ["Sankey Tank Sunset", "Amoeba Bowling Arena"]},
                {"name": "Kabir", "budget": 850, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["SkyJumper Trampoline", "VV Puram Food Street"]},
                {"name": "Meera", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Sankey Tank Sunset", "Commercial Street Walk"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Cubbon Park Stroll"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sankey Tank Sunset"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["VV Puram Food Street"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Bangalore Palace", "Amoeba Bowling Arena"]},
                {"name": "Siddharth", "budget": 950, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Orion Mall PVR IMAX", "VV Puram Food Street"]},
                {"name": "Priya", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Sankey Tank Sunset", "Indiranagar Café Lunch"]},
            ],
        },
    },
    "Delhi": {
        "stops": [
            FreeStop(0, "CP Morning Chai Point", 1.0, "Morning", "Food", "☕", 4.6, "Free entry; pay for chai/snacks"),
            FreeStop(1, "Lodhi Garden Walk", 1.5, "Morning", "Outdoors", "🌳", 4.8, "Free heritage park & lawns"),
            Stop(2, "Humayun's Tomb", 35, 2.0, "Morning", "Culture", "🏰", 4.8, "Entry fee ₹35/Indian adult"),
            Stop(3, "Select Citywalk PVR", 350, 2.5, "Afternoon", "Entertainment", "🎬", 4.7, "Movie ticket ~₹350/person"),
            FreeStop(4, "Timezone Arcade Delhi", 1.5, "Afternoon", "Gaming", "🕹️", 4.6, "Free entry; pay per game"),
            Stop(5, "SkyJumper Rohini", 600, 1.5, "Afternoon", "Gaming", "🤸", 4.5, "1-hr jump ticket ~₹600"),
            FreeStop(6, "Connaught Café Lunch", 1.5, "Afternoon", "Food", "🍛", 4.6, "Free entry; pay for order"),
            FreeStop(7, "Chandni Chowk Feast", 2.0, "Evening", "Food", "🌮", 4.9, "Free entry iconic food street"),
            FreeStop(8, "Hauz Khas Lake Sunset", 1.0, "Evening", "Outdoors", "🌇", 4.7, "Free lakeside deer-park walk"),
            FreeStop(9, "Sarojini Nagar Market", 1.5, "Evening", "Culture", "🛍️", 4.7, "Free entry thrift shopping"),
        ],
        "presets": {
            "Custom": None,
            "🎓 College Squad (4 Friends)": [
                {"name": "Aarav", "budget": 750, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["CP Morning Chai Point", "Chandni Chowk Feast"]},
                {"name": "Diya", "budget": 650, "slots": ["Afternoon", "Evening"], "must_do": ["Hauz Khas Lake Sunset", "Timezone Arcade Delhi"]},
                {"name": "Kabir", "budget": 800, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["SkyJumper Rohini", "Chandni Chowk Feast"]},
                {"name": "Meera", "budget": 600, "slots": ["Afternoon", "Evening"], "must_do": ["Hauz Khas Lake Sunset", "Sarojini Nagar Market"]},
            ],
            "💸 Budget Hangout (₹350 Max)": [
                {"name": "Rohan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Lodhi Garden Walk"]},
                {"name": "Neha", "budget": 400, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Hauz Khas Lake Sunset"]},
                {"name": "Vihaan", "budget": 350, "slots": ["Morning", "Evening"], "must_do": ["Chandni Chowk Feast"]},
            ],
            "⚡ Weekend Fun (3 Friends)": [
                {"name": "Ananya", "budget": 1000, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Humayun's Tomb", "Timezone Arcade Delhi"]},
                {"name": "Siddharth", "budget": 950, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Select Citywalk PVR", "Chandni Chowk Feast"]},
                {"name": "Priya", "budget": 900, "slots": ["Morning", "Afternoon", "Evening"], "must_do": ["Hauz Khas Lake Sunset", "Connaught Café Lunch"]},
            ],
        },
    },
}

CITIES = list(CITY_DATA.keys())
DEFAULT_CITY = "Ahmedabad"

# Backward-compatible defaults
STOPS = CITY_DATA[DEFAULT_CITY]["stops"]
PRESETS = CITY_DATA[DEFAULT_CITY]["presets"]


def get_city_stops(city_name: str) -> list:
    """Returns default Stop list for the selected city."""
    return list(CITY_DATA.get(city_name, CITY_DATA[DEFAULT_CITY])["stops"])


def get_city_presets(city_name: str) -> dict:
    """Returns 1-click demo presets matching the selected city's stops."""
    return CITY_DATA.get(city_name, CITY_DATA[DEFAULT_CITY])["presets"]


def build_travel_matrix(stops: list) -> np.ndarray:
    """Returns an N x N NumPy travel-time matrix, expanding cleanly for custom stops."""
    n = len(stops)
    base = TRAVEL_TIME_MATRIX.shape[0]
    mat = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(n):
            if i == j:
                mat[i, j] = 0
            elif i < base and j < base:
                mat[i, j] = TRAVEL_TIME_MATRIX[i, j]
            else:
                mat[i, j] = 10 + (abs(i - j) * 6) % 20
    return mat


def get_travel_time(stop_a_id: int, stop_b_id: int, matrix: np.ndarray = None) -> int:
    mat = TRAVEL_TIME_MATRIX if matrix is None else matrix
    if stop_a_id < mat.shape[0] and stop_b_id < mat.shape[1]:
        return int(mat[stop_a_id, stop_b_id])
    return 15


def get_travel_cost(stop_a_id: int, stop_b_id: int, rate_per_min: float = 1.0, matrix: np.ndarray = None) -> int:
    mins = get_travel_time(stop_a_id, stop_b_id, matrix=matrix)
    return int(round(mins * rate_per_min))


def get_affordable_stops(stops: list, group_budget: int) -> list:
    """Finds stops within budget using NumPy np.where()."""
    costs = np.array([s.cost for s in stops])
    indices = np.where(costs <= group_budget)[0]
    return [stops[i].name for i in indices]
