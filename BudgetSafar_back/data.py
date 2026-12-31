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


# =====================================================================
# XAMPP MySQL / MariaDB Connection, Auto-Setup & Custom Stops Storage
# Default config matches fresh XAMPP: 127.0.0.1:3306, root, password ""
# =====================================================================
import hashlib
import os
import secrets
from contextlib import contextmanager

try:
    import pymysql
    from pymysql.cursors import DictCursor
    PYMYSQL_AVAILABLE = True
except ImportError:
    pymysql = None
    DictCursor = None
    PYMYSQL_AVAILABLE = False

DB_CONFIG = {
    "host": os.getenv("BS_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("BS_DB_PORT", "3306")),
    "user": os.getenv("BS_DB_USER", "root"),
    "password": os.getenv("BS_DB_PASSWORD", ""),
    "database": os.getenv("BS_DB_NAME", "budgetsafar"),
    "charset": "utf8mb4",
    "autocommit": False,
}

CITY_META = {
    "Ahmedabad": ("🏛️", "Gujarat", "Stepwells, riverfronts & Manek Chowk nights"),
    "Surat": ("🌊", "Gujarat", "Dumas waves, gaming & street-food vibes"),
    "Vadodara": ("👑", "Gujarat", "Royal palaces, parks & Ratri Bazaar"),
    "Mumbai": ("🌆", "Maharashtra", "Sea breeze, cafés & Colaba buzz"),
    "Pune": ("⛰️", "Maharashtra", "Hill treks, Irani chai & FC Road"),
    "Jaipur": ("🏰", "Rajasthan", "Pink City forts, sunsets & Masala Chowk"),
    "Bengaluru": ("🌳", "Karnataka", "Filter coffee, Cubbon Park & bowling"),
    "Delhi": ("🕌", "NCR", "Mughal heritage, thrift markets & chaat"),
}

_DB_INITIALIZED = False


def get_connection(include_db: bool = True):
    """Opens a PyMySQL connection to XAMPP MySQL."""
    if not PYMYSQL_AVAILABLE:
        raise RuntimeError("PyMySQL is not installed. Run: pip install pymysql")
    cfg = dict(DB_CONFIG)
    if not include_db:
        cfg.pop("database", None)
    return pymysql.connect(cursorclass=DictCursor, **cfg)


@contextmanager
def db_cursor(commit: bool = False):
    """Context manager yielding a DictCursor and closing cleanly."""
    conn = get_connection(include_db=True)
    try:
        with conn.cursor() as cur:
            yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_mysql_db() -> bool:
    """Auto-creates the `budgetsafar` DB, tables, demo user, 8 cities & 80 stops in XAMPP MySQL."""
    global _DB_INITIALIZED
    if not PYMYSQL_AVAILABLE:
        return False
    db_name = DB_CONFIG["database"]
    try:
        # Step 1: Create database if missing
        conn = get_connection(include_db=False)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            conn.commit()
        finally:
            conn.close()

        # Step 2: Create tables & seed defaults
        with db_cursor(commit=True) as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(60) NOT NULL UNIQUE,
                    full_name VARCHAR(120) NOT NULL,
                    salt VARCHAR(32) NOT NULL,
                    password_hash CHAR(64) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS cities (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(80) NOT NULL UNIQUE,
                    emoji VARCHAR(16) NOT NULL DEFAULT '📍',
                    state_name VARCHAR(80) NOT NULL DEFAULT '',
                    tagline VARCHAR(200) NOT NULL DEFAULT ''
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS stops (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    city_id INT NOT NULL,
                    stop_order INT NOT NULL DEFAULT 0,
                    name VARCHAR(120) NOT NULL,
                    cost INT NOT NULL DEFAULT 0,
                    duration_hrs DECIMAL(4,2) NOT NULL DEFAULT 1.50,
                    time_slot ENUM('Morning','Afternoon','Evening') NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    emoji VARCHAR(16) NOT NULL DEFAULT '📍',
                    rating DECIMAL(3,1) NOT NULL DEFAULT 4.5,
                    vibe VARCHAR(200) NOT NULL DEFAULT '',
                    is_free TINYINT(1) NOT NULL DEFAULT 0,
                    is_custom TINYINT(1) NOT NULL DEFAULT 0,
                    created_by_user_id INT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY uq_city_stop (city_id, name),
                    CONSTRAINT fk_stops_city FOREIGN KEY (city_id) REFERENCES cities(id) ON DELETE CASCADE,
                    CONSTRAINT fk_stops_user FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_trips (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    trip_code VARCHAR(32) NOT NULL UNIQUE,
                    user_id INT NOT NULL,
                    city_id INT NULL,
                    city_name VARCHAR(80) NOT NULL,
                    label VARCHAR(200) NOT NULL,
                    vibe_title VARCHAR(120) NOT NULL,
                    trip_date DATE NOT NULL,
                    start_time VARCHAR(10) NOT NULL DEFAULT '10:00',
                    group_budget INT NOT NULL DEFAULT 0,
                    activity_cost INT NOT NULL DEFAULT 0,
                    travel_cost INT NOT NULL DEFAULT 0,
                    travel_time_mins INT NOT NULL DEFAULT 0,
                    total_cost INT NOT NULL DEFAULT 0,
                    total_time_hrs DECIMAL(5,2) NOT NULL DEFAULT 0.00,
                    score INT NOT NULL DEFAULT 0,
                    discount_saved INT NOT NULL DEFAULT 0,
                    happiness_pct INT NOT NULL DEFAULT 100,
                    travel_legs_json TEXT NOT NULL,
                    friend_matches_json TEXT NOT NULL,
                    source_app ENUM('backend','frontend') NOT NULL DEFAULT 'backend',
                    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_trips_user (user_id),
                    CONSTRAINT fk_trips_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    CONSTRAINT fk_trips_city FOREIGN KEY (city_id) REFERENCES cities(id) ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_trip_stops (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    trip_id INT NOT NULL,
                    stop_order INT NOT NULL DEFAULT 0,
                    stop_num INT NOT NULL DEFAULT 0,
                    name VARCHAR(120) NOT NULL,
                    cost INT NOT NULL DEFAULT 0,
                    eff_cost INT NOT NULL DEFAULT 0,
                    duration_hrs DECIMAL(4,2) NOT NULL DEFAULT 1.50,
                    time_slot VARCHAR(20) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    emoji VARCHAR(16) NOT NULL DEFAULT '📍',
                    rating DECIMAL(3,1) NOT NULL DEFAULT 4.5,
                    vibe VARCHAR(200) NOT NULL DEFAULT '',
                    is_free TINYINT(1) NOT NULL DEFAULT 0,
                    INDEX idx_trip_stops_trip (trip_id),
                    CONSTRAINT fk_trip_stops_trip FOREIGN KEY (trip_id) REFERENCES saved_trips(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_trip_friends (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    trip_id INT NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    max_budget INT NOT NULL DEFAULT 0,
                    free_slots_json TEXT NOT NULL,
                    must_do_stops_json TEXT NOT NULL,
                    INDEX idx_trip_friends_trip (trip_id),
                    CONSTRAINT fk_trip_friends_trip FOREIGN KEY (trip_id) REFERENCES saved_trips(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )

            # Seed demo user (demo / demo123)
            cur.execute("SELECT id FROM users WHERE username = 'demo'")
            if not cur.fetchone():
                salt = secrets.token_hex(8)
                pw_hash = hashlib.sha256(f"{salt}:demo123".encode("utf-8")).hexdigest()
                cur.execute(
                    "INSERT INTO users (username, full_name, salt, password_hash) VALUES (%s, %s, %s, %s)",
                    ("demo", "Demo Traveller", salt, pw_hash),
                )

            # Seed cities & default stops from CITY_DATA
            for city_name, city_info in CITY_DATA.items():
                emoji, state_name, tagline = CITY_META.get(city_name, ("📍", "India", ""))
                cur.execute(
                    """
                    INSERT INTO cities (name, emoji, state_name, tagline)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE emoji = VALUES(emoji), state_name = VALUES(state_name), tagline = VALUES(tagline)
                    """,
                    (city_name, emoji, state_name, tagline),
                )
                cur.execute("SELECT id FROM cities WHERE name = %s", (city_name,))
                city_id = int(cur.fetchone()["id"])
                for idx, s in enumerate(city_info["stops"]):
                    is_free = 1 if (isinstance(s, FreeStop) or s.cost == 0) else 0
                    cur.execute(
                        """
                        INSERT IGNORE INTO stops (
                            city_id, stop_order, name, cost, duration_hrs, time_slot,
                            category, emoji, rating, vibe, is_free, is_custom
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 0)
                        """,
                        (
                            city_id, idx, s.name, int(s.cost), float(s.duration_hrs),
                            s.time_slot, s.category, s.emoji, float(s.rating), s.vibe, is_free,
                        ),
                    )
        _DB_INITIALIZED = True
        return True
    except Exception:
        return False


def is_db_available() -> bool:
    """Checks XAMPP MySQL connectivity and ensures schema exists once."""
    if not PYMYSQL_AVAILABLE:
        return False
    if not _DB_INITIALIZED:
        return init_mysql_db()
    try:
        with db_cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except Exception:
        return False


def load_custom_stops(city_name: str, base_count: int = 10) -> list:
    """Loads custom stops for a city from MySQL. Returns [] if MySQL is offline."""
    if not is_db_available():
        return []
    try:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT s.*
                FROM stops s
                JOIN cities c ON c.id = s.city_id
                WHERE c.name = %s AND s.is_custom = 1
                ORDER BY s.stop_order ASC, s.id ASC
                """,
                (city_name,),
            )
            rows = cur.fetchall()
        out = []
        for idx, r in enumerate(rows):
            stop_id = base_count + idx
            if r["is_free"] or int(r["cost"]) == 0:
                out.append(
                    FreeStop(
                        stop_id, r["name"], float(r["duration_hrs"]), r["time_slot"],
                        category=r["category"], emoji=r["emoji"], rating=float(r["rating"]),
                        vibe=r["vibe"] or "Custom free spot",
                    )
                )
            else:
                out.append(
                    Stop(
                        stop_id, r["name"], int(r["cost"]), float(r["duration_hrs"]), r["time_slot"],
                        category=r["category"], emoji=r["emoji"], rating=float(r["rating"]),
                        vibe=r["vibe"] or "Custom squad pick",
                    )
                )
        return out
    except Exception:
        return []


def add_custom_stop(city_name: str, username: str, spot: Stop) -> tuple:
    """Saves a custom stop into MySQL `stops` table. Returns (saved_to_db: bool, message: str)."""
    if not is_db_available():
        return False, "Saved in current session (MySQL offline)."
    try:
        with db_cursor(commit=True) as cur:
            cur.execute("SELECT id FROM cities WHERE name = %s", (city_name,))
            city_row = cur.fetchone()
            if not city_row:
                return False, f"City '{city_name}' not found in MySQL."
            city_id = int(city_row["id"])

            cur.execute("SELECT id FROM users WHERE username = %s", (username.strip().lower(),))
            user_row = cur.fetchone()
            user_id = int(user_row["id"]) if user_row else None

            cur.execute(
                "SELECT id FROM stops WHERE city_id = %s AND LOWER(name) = LOWER(%s)",
                (city_id, spot.name),
            )
            if cur.fetchone():
                return False, "That destination already exists in MySQL!"

            cur.execute("SELECT COALESCE(MAX(stop_order), -1) + 1 AS next_ord FROM stops WHERE city_id = %s", (city_id,))
            next_ord = int(cur.fetchone()["next_ord"])

            cur.execute(
                """
                INSERT INTO stops (
                    city_id, stop_order, name, cost, duration_hrs, time_slot,
                    category, emoji, rating, vibe, is_free, is_custom, created_by_user_id
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1, %s)
                """,
                (
                    city_id, next_ord, spot.name, int(spot.cost), float(spot.duration_hrs),
                    spot.time_slot, spot.category, spot.emoji, float(spot.rating), spot.vibe,
                    1 if isinstance(spot, FreeStop) or spot.cost == 0 else 0, user_id,
                ),
            )
        return True, f"Saved {spot.emoji} {spot.name} to MySQL!"
    except Exception as exc:
        return False, f"Session only (DB error: {exc})"


def reset_custom_stops(city_name: str) -> bool:
    """Deletes all custom stops for a city from MySQL."""
    if not is_db_available():
        return False
    try:
        with db_cursor(commit=True) as cur:
            cur.execute(
                """
                DELETE s FROM stops s
                JOIN cities c ON c.id = s.city_id
                WHERE c.name = %s AND s.is_custom = 1
                """,
                (city_name,),
            )
        return True
    except Exception:
        return False
