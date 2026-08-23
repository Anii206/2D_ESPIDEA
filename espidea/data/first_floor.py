"""
First Floor Architectural Layout Data Builder
Building Footprint: 30.0m wide x 20.0m deep (~480 m²)
"""

from ..models.room import Room, SubRoom
from ..models.elements import Door, WindowSegment, Furniture

def build_floor_data():
    rooms     = []
    doors     = []
    windows   = []
    furniture = []

    # ═══════════════════════════════════════════
    # FRONT ZONE  y = 0 → 5  (South face)
    # ═══════════════════════════════════════════

    # [F1] Front Covered Verandah  (full-width, shallow)
    verandah = Room("Front Verandah", 0.0, 0.0, 30.0, 2.5,
                    color="#e8f5e9", category="Outdoor")
    rooms.append(verandah)

    # [F2] Double Garage  (left side of front)
    garage = Room("Double Garage", 0.0, 2.5, 8.0, 4.5,
                  color="#eceff1", category="Garage")
    rooms.append(garage)
    windows += [WindowSegment(0.0, 4.5, 2.5, "v"),
                WindowSegment(0.0, 6.0, 2.5, "v")]
    doors.append(Door(4.0, 2.5, 1.2, "h", 1))   # Garage main gate gap

    # [F3] Laundry / Utility Room  (beside garage)
    utility = Room("Laundry & Utility", 8.0, 2.5, 4.0, 4.5,
                   color="#f3e5f5", category="Utility",
                   sub_rooms=[
                       SubRoom("Linen Closet", 8.0, 4.5, 2.0, 2.5, "#fce4ec", "Closet"),
                   ])
    rooms.append(utility)
    doors.append(Door(10.0, 2.5, 0.9, "h", 1))

    # [F4] Grand Entry Foyer  (centre front)
    foyer = Room("Grand Entry Foyer", 12.0, 2.5, 6.0, 4.5,
                 color="#fff9c4", category="Foyer",
                 sub_rooms=[
                     SubRoom("Coat Closet", 17.5, 3.5, 1.5, 1.5, "#ffe0b2", "Closet"),
                 ])
    rooms.append(foyer)
    windows += [WindowSegment(13.5, 2.5, 2.0, "h"),
                WindowSegment(15.5, 2.5, 1.5, "h")]
    doors.append(Door(14.5, 2.5, 1.2, "h", 1))  # Main entrance door

    # [F5] Home Theatre / Media Room  (right front)
    media_wc = SubRoom("Media WC", 26.0, 5.0, 2.0, 2.0, "#e0f7fa", "Toilet")
    media = Room("Home Theatre & Media Room", 20.0, 2.5, 10.0, 4.5,
                 color="#e8eaf6", category="Entertainment",
                 sub_rooms=[media_wc])
    rooms.append(media)
    windows += [WindowSegment(24.0, 2.5, 2.0, "h"),
                WindowSegment(30.0, 3.0, 2.0, "v")]
    doors.append(Door(20.0, 4.5, 0.9, "v", 1))

    # ═══════════════════════════════════════════
    # MIDDLE ZONE  y = 5 → 13
    # ═══════════════════════════════════════════

    # [L1] Master Bedroom Suite
    master_ensuite  = SubRoom("Master Ensuite Bath", 0.0, 5.0,  3.5, 3.5, "#e0f7fa", "Ensuite Bath")
    master_walkin   = SubRoom("Walk-in Wardrobe",    0.0, 8.5,  3.5, 3.0, "#f3e5f5", "Wardrobe")
    master_sitting  = SubRoom("Sitting Alcove",      3.5, 5.0,  2.0, 2.0, "#fff8e1", "Sitting")
    master = Room("Master Bedroom Suite", 0.0, 5.0, 10.0, 8.0,
                  color="#fff8e1", category="Master Bedroom",
                  sub_rooms=[master_ensuite, master_walkin, master_sitting])
    rooms.append(master)
    windows += [WindowSegment(0.0, 8.0, 1.8, "v"),
                WindowSegment(0.0, 10.5, 1.8, "v"),
                WindowSegment(3.0, 13.0, 2.0, "h")]
    doors.append(Door(5.5, 5.0, 0.9, "h", 1))   # Master suite entry
    doors.append(Door(1.5, 8.5, 0.8, "h", -1))  # Ensuite door
    doors.append(Door(1.5, 8.5, 0.8, "h",  1))  # Walk-in door

    # [C1] Living & Dining Open Plan
    kitchen_island = SubRoom("Kitchen Island",     14.0, 10.5, 2.5, 1.2, "#fff9c4", "Kitchen Feature")
    kitchen_pantry = SubRoom("Walk-in Pantry",     19.5, 9.5,  2.5, 2.5, "#ffe0b2", "Pantry")
    dining_bay     = SubRoom("Dining Bay Window",  12.5, 7.0,  3.0, 2.5, "#f1f8e9", "Dining Area")
    open_plan = Room("Open-Plan Living & Kitchen", 10.0, 5.0, 12.0, 8.0,
                     color="#fafafa", category="Living/Kitchen",
                     sub_rooms=[kitchen_island, kitchen_pantry, dining_bay])
    rooms.append(open_plan)
    windows += [WindowSegment(12.0, 13.0, 2.5, "h"),
                WindowSegment(16.0, 13.0, 2.5, "h"),
                WindowSegment(10.0, 7.0,  2.0, "v"),
                WindowSegment(10.0, 10.0, 2.0, "v")]
    doors.append(Door(10.0, 6.5, 0.9, "v", 1))   # Living to Left Wing
    doors.append(Door(22.0, 5.0, 0.9, "h", 1))   # Living to Right Wing

    # [R1] Bedroom 3 (Junior Master)
    bed3_ensuite = SubRoom("Ensuite Bath 3", 22.0, 5.0, 3.0, 3.0, "#e0f7fa", "Ensuite Bath")
    bed3_wardrobe = SubRoom("Built-in Wardrobe", 25.0, 5.0, 2.0, 3.0, "#f3e5f5", "Wardrobe")
    bed3 = Room("Bedroom 3 (Junior Master)", 22.0, 5.0, 8.0, 4.0,
                color="#fff3e0", category="Bedroom",
                sub_rooms=[bed3_ensuite, bed3_wardrobe])
    rooms.append(bed3)
    windows += [WindowSegment(30.0, 6.5, 2.0, "v"),
                WindowSegment(24.5, 9.0, 2.0, "h")]
    doors.append(Door(29.5, 9.0, 0.8, "h", -1))
    doors.append(Door(29.5, 9.0, 0.8, "h",  1))

    # [R2] Bedroom 4
    bed4_wardrobe = SubRoom("Built-in Wardrobe", 25.5, 9.0, 2.0, 2.5, "#f3e5f5", "Wardrobe")
    bed4 = Room("Bedroom 4", 22.0, 9.0, 8.0, 4.0,
                color="#f3e5f5", category="Bedroom",
                sub_rooms=[bed4_wardrobe])
    rooms.append(bed4)
    windows += [WindowSegment(30.0, 10.0, 2.0, "v")]
    doors.append(Door(22.0, 10.5, 0.9, "v", 1))

    # ═══════════════════════════════════════════
    # REAR ZONE  y = 13 → 20
    # ═══════════════════════════════════════════

    # [B1] Home Gym
    gym_shower = SubRoom("Gym Shower Room", 0.0, 13.0, 2.5, 2.5, "#e0f7fa", "Shower")
    gym = Room("Home Gym & Fitness Room", 0.0, 13.0, 10.0, 5.0,
               color="#e8f5e9", category="Gym",
               sub_rooms=[gym_shower])
    rooms.append(gym)
    windows += [WindowSegment(1.5, 18.0, 2.5, "h"),
                WindowSegment(5.0, 18.0, 2.5, "h"),
                WindowSegment(0.0, 14.5, 1.8, "v")]
    doors.append(Door(5.5, 13.0, 0.9, "h", 1))

    # [B2] Central Corridor & Staircase Hub
    stair_core  = SubRoom("Staircase Core",  11.0, 14.5, 4.0, 4.0, "#b0bec5", "Stairs")
    guest_wc    = SubRoom("Guest Cloakroom",  15.5, 14.0, 2.5, 2.0, "#e0f7fa", "WC")
    central_cor = Room("Central Corridor & Stair Hub", 10.0, 13.0, 12.0, 5.0,
                       color="#ede7f6", category="Hallway",
                       sub_rooms=[stair_core, guest_wc])
    rooms.append(central_cor)
    windows += [WindowSegment(12.0, 18.0, 2.5, "h")]
    doors.append(Door(10.0, 13.0, 0.9, "v", 1))
    doors.append(Door(22.0, 13.0, 0.9, "v", -1))

    # [B3] Kids Playroom / Study Room
    kids_storage = SubRoom("Kids Storage & Toy Room", 25.0, 15.0, 3.0, 3.0, "#fff9c4", "Storage")
    kids_reading = SubRoom("Reading Nook", 22.0, 16.0, 2.5, 2.0, "#fce4ec", "Reading")
    kids = Room("Kids Playroom & Study", 22.0, 13.0, 8.0, 5.0,
                color="#fce4ec", category="Playroom",
                sub_rooms=[kids_storage, kids_reading])
    rooms.append(kids)
    windows += [WindowSegment(23.5, 18.0, 2.5, "h"),
                WindowSegment(27.0, 18.0, 2.0, "h"),
                WindowSegment(30.0, 14.5, 2.0, "v")]
    doors.append(Door(24.0, 13.0, 0.9, "h", 1))

    # [B4] Rear Open Terrace (full width)
    terrace_bbq = SubRoom("BBQ & Outdoor Kitchen", 10.0, 18.0, 5.0, 2.0, "#c8e6c9", "BBQ")
    terrace_sit = SubRoom("Terrace Sitting Lounge",  0.0, 18.0, 8.0, 2.0, "#e8f5e9", "Sitting")
    terrace = Room("Rear Covered Terrace & Garden", 0.0, 18.0, 30.0, 2.0,
                   color="#e8f5e9", category="Outdoor",
                   sub_rooms=[terrace_bbq, terrace_sit])
    rooms.append(terrace)

    # ═══════════════════════════════════════════
    # FURNITURE
    # ═══════════════════════════════════════════
    furniture += [
        Furniture("King Bed",        1.5,  10.0, 2.2, 2.0, "#3f51b5"),
        Furniture("Nightstand L",    0.8,  10.0, 0.5, 0.5, "#5d4037"),
        Furniture("Nightstand R",    3.9,  10.0, 0.5, 0.5, "#5d4037"),
        Furniture("Dressing Table",  5.5,   5.2, 1.5, 0.7, "#8d6e63"),
        Furniture("Bathtub",         0.3,   5.2, 1.5, 0.8, "#00acc1"),
        Furniture("Vanity",          2.2,   5.2, 1.0, 0.5, "#b2ebf2"),
        Furniture("3-Seat Sofa",    10.5,   7.0, 3.0, 1.2, "#7b1fa2"),
        Furniture("Armchair L",     10.5,   5.5, 1.0, 1.0, "#9c27b0"),
        Furniture("Armchair R",     13.0,   5.5, 1.0, 1.0, "#9c27b0"),
        Furniture("Coffee Table",   11.8,   6.2, 1.5, 0.8, "#a1887f"),
        Furniture("TV Unit",        14.5,   5.2, 3.5, 0.5, "#263238"),
        Furniture("Dining Table",   13.0,   8.5, 3.5, 1.5, "#5d4037"),
        Furniture("Chair x6",       12.5,   8.0, 4.5, 0.5, "#6d4c41"),
        Furniture("Kitchen Counter",17.5,   5.2, 4.0, 0.8, "#78909c"),
        Furniture("Fridge",         21.5,   5.2, 0.8, 0.9, "#546e7a"),
        Furniture("Microwave/Oven", 21.5,   6.5, 0.8, 0.8, "#607d8b"),
        Furniture("Double Bed",     23.5,   6.5, 1.8, 1.8, "#00897b"),
        Furniture("Wardrobe B3",    27.5,   5.2, 2.0, 0.6, "#4e342e"),
        Furniture("Single Bed 4",   23.5,  10.5, 1.6, 2.0, "#1976d2"),
        Furniture("Desk B4",        27.5,   9.2, 2.0, 0.8, "#37474f"),
        Furniture("Treadmill",       0.5,  13.3, 0.8, 1.8, "#455a64"),
        Furniture("Weight Bench",    2.5,  13.3, 1.5, 0.7, "#37474f"),
        Furniture("Yoga Mat Area",   4.0,  15.5, 3.5, 2.5, "#81c784"),
        Furniture("Hall Console",   12.5,   3.5, 2.0, 0.5, "#8d6e63"),
        Furniture("Entry Bench",    15.5,   3.0, 1.5, 0.5, "#6d4c41"),
        Furniture("Car 1",           0.5,   3.0, 2.2, 4.0, "#90a4ae"),
        Furniture("Car 2",           3.5,   3.0, 2.2, 4.0, "#b0bec5"),
        Furniture("Bunk Bed",       22.5,  13.3, 1.5, 2.5, "#ef5350"),
        Furniture("Kids Desk",      27.5,  13.3, 2.0, 0.8, "#ff8a65"),
        Furniture("Outdoor Sofa",    1.0,  18.2, 3.0, 1.2, "#66bb6a"),
        Furniture("BBQ Grill",      10.5,  18.2, 1.2, 0.8, "#455a64"),
        Furniture("Garden Table",   16.0,  18.2, 2.5, 1.0, "#8d6e63"),
    ]

    # Extra windows
    windows += [
        WindowSegment( 1.5,  0.0, 4.0, "h"),
        WindowSegment( 9.0,  0.0, 3.0, "h"),
        WindowSegment(17.0,  0.0, 4.0, "h"),
        WindowSegment(23.0,  0.0, 5.0, "h"),
        WindowSegment(30.0,  2.5, 2.0, "v"),
        WindowSegment(30.0, 16.0, 2.0, "v"),
        WindowSegment( 0.0,  3.5, 2.0, "v"),
        WindowSegment( 0.0, 16.0, 2.0, "v"),
    ]

    return rooms, doors, windows, furniture
