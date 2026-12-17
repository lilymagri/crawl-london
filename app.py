import json
import math
import html
import hashlib
from pathlib import Path
from math import radians, sin, cos, sqrt, atan2

import streamlit as st
import folium

from streamlit_folium import st_folium


# ==========================================
# 1. APP CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CRAWL. | London Pub Crawl Planner",
    page_icon="🍻",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent

MASTER_FILE = BASE_DIR / "master_pubs.json"


# ==========================================
# 2. APP STYLING
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F7F7F2;
}

/* Main content */
.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Hide sidebar */
section[data-testid="stSidebar"] {
    display: none;
}

[data-testid="collapsedControl"] {
    display: none;
}

/* Headings */
h1, h2, h3 {
    color: #18392B;
    font-family: 'Segoe UI', sans-serif;
    letter-spacing: -0.5px;
}

/* Buttons */
.stButton > button {
    border-radius: 12px;
    background-color: #18392B;
    color: #FFFFFF;
    border: none;
    padding: 0.6rem 1.2rem;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #285B43;
    color: #FFFFFF;
}

/* Inputs */
div[data-baseweb="select"] > div {
    border-radius: 12px;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}

div[data-testid="stVerticalBlockBorderWrapper"] h3 {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.4px;
    margin-bottom: 8px;
}

div[data-testid="stVerticalBlockBorderWrapper"] p {
    font-size: 13px;
    line-height: 1.6;
}

/* Header */
.crawl-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;
    padding: 10px 0 30px;
    border-bottom: 1px solid #E3E8E1;
    margin-bottom: 28px;
}

.crawl-brand {
    font-family: 'Segoe UI', sans-serif;
    font-size: 52px;
    font-weight: 900;
    letter-spacing: -3px;
    line-height: 1;
    color: #18392B;
}

.crawl-brand span {
    color: #94C83D;
}

.crawl-tagline {
    font-size: 14px;
    color: #6B756F;
    margin: 10px 0 0;
}

.crawl-badge {
    background: #E7F4CF;
    color: #18392B;
    padding: 10px 16px;
    border-radius: 100px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

/* Route summary */
.route-summary {
    margin-bottom: 24px;
}

.route-label {
    font-size: 13px;
    color: #6B756F;
}

.route-distance {
    font-size: 22px;
    font-weight: 700;
    color: #18392B;
    margin-top: 4px;
}

.route-divider {
    border: none;
    border-top: 1px solid #E3E8E1;
    margin-top: 20px;
}

/* Mobile */
@media (max-width: 600px) {
    .crawl-brand {
        font-size: 38px;
    }

    .crawl-badge {
        font-size: 9px;
        padding: 8px 10px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. HEADER
# ==========================================

st.markdown("""
<div class="crawl-header">
    <div>
        <div class="crawl-brand">
            CRAWL<span>.</span>
        </div>
        <p class="crawl-tagline">
            Its time for a crawl!
        </p>
    </div>
    <div class="crawl-badge">
        LONDON EDITION
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 4. LONDON LOCATIONS
# ==========================================

areas = {
    "Clapham": [51.4615, -0.1380],
    "Soho": [51.5137, -0.1320],
    "Shoreditch": [51.5245, -0.0770],
    "Brixton": [51.4627, -0.1145],
    "Camden": [51.5390, -0.1426],
    "Westminster": [51.5007, -0.1246],
    "Victoria": [51.4965, -0.1447],
    "Vauxhall": [51.4861, -0.1229],
    "St Paul's": [51.5138, -0.0984],
    "Nine Elms": [51.4812, -0.1285],
    "Clapham Junction": [51.4643, -0.1703],
    "Stockwell": [51.4723, -0.1228],
    "Camberwell": [51.4745, -0.0935],
    "Mansion House": [51.5127, -0.0940],
    "Bank": [51.5133, -0.0886],
    "King's Cross": [51.5308, -0.1238],
    "Fulham": [51.4800, -0.1950],
    "Notting Hill": [51.5090, -0.1960],
    "Kentish Town": [51.5507, -0.1402],
    "West Hampstead": [51.5468, -0.1901],
    "Finsbury Park": [51.5642, -0.1065],
    "Holborn": [51.5174, -0.1201],
    "Wandsworth": [51.4571, -0.1932],
    "Balham": [51.4433, -0.1525],
    "London Bridge": [51.5051, -0.0860],
    "Bermondsey": [51.4979, -0.0637],
    "Richmond": [51.4633, -0.3013],
    "Kew": [51.4770, -0.2850]


}


regions = {
    "Central London": [
        "Soho",
        "Westminster",
        "Victoria",
        "St Paul's",
        "Mansion House",
        "Bank",
        "Holborn",
        "London Bridge"
    ],

    "North London": [
        "Camden",
        "King's Cross",
        "Kentish Town",
        "West Hampstead",
        "Finsbury Park"

    ],

    "South London": [
        "Clapham",
        "Clapham Junction",
        "Brixton",
        "Stockwell",
        "Camberwell",
        "Vauxhall",
        "Nine Elms",
        "Wandsworth",
        "Balham",
        "Bermondsey"
    ],

    "East London": [
        "Shoreditch"
    ],

    "West London": [
        "Fulham",
        "Notting Hill",
        "Richmond",
        "Kew"
    ]
}


# ==========================================
# 5. FEATURE DEFINITIONS
# ==========================================

FEATURE_OPTIONS = {
    "🍑 Jubel": "jubel",
    "🌳 Beer garden": "beer_garden",
    "☀️ Outdoor seating": "outdoor_seating",
    "⚽ Live sport": "live_sport",
    "🍺 Real ale": "real_ale",
    "🔥 Real fire": "real_fire",
    "🐶 Dog-friendly": "dog_friendly",
    "🚬 Smoking outside": "smoking"
}


# ==========================================
# 6. DISTANCE CALCULATIONS
# ==========================================

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance in metres."""

    R = 6371000

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    return 2 * R * atan2(
        sqrt(a),
        sqrt(1 - a)
    )


def get_pub_id(pub):
    """Return a stable identifier for a pub."""

    pub_id = pub.get("id")

    if pub_id:
        return str(pub_id)

    return (
        f"{pub.get('name', '')}_"
        f"{pub['lat']:.6f}_"
        f"{pub['lon']:.6f}"
    )


# ==========================================
# 7. MASTER DATA LOADING
# ==========================================

@st.cache_data(show_spinner=False)
def load_master_data(file_modified):
    """Load master data and cache it until the file changes."""

    with open(MASTER_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def matches_active_filters(pub, active_filters):
    """Check that every selected feature is confirmed."""

    for feature in active_filters:

        if feature == "smoking":

            smoking_value = str(
                pub.get("smoking") or ""
            ).strip().lower()

            if smoking_value not in ["outside", "separated"]:
                return False

        else:

            if pub.get(feature) is not True:
                return False

    return True


def get_master_pubs(
    data,
    lat,
    lon,
    radius,
    active_filters
):
    """Filter pubs by features and geographic distance."""

    matching_pubs = []

    for pub in data:

        # Apply all feature filters
        if not matches_active_filters(pub, active_filters):
            continue

        pub_lat = pub.get("latitude")
        pub_lon = pub.get("longitude")

        if pub_lat is None or pub_lon is None:
            continue

        distance = calculate_distance(
            lat,
            lon,
            pub_lat,
            pub_lon
        )

        if distance > radius:
            continue

        matching_pubs.append({
            **pub,

            # App-compatible coordinates
            "lat": pub_lat,
            "lon": pub_lon,

            # Jubel compatibility
            "pub_pints": pub.get("jubel_pints"),
            "pub_cans": pub.get("jubel_cans"),

            "distance": distance
        })

    matching_pubs.sort(
        key=lambda p: p["distance"]
    )

    return matching_pubs


# ==========================================
# 8. PUB INFORMATION
# ==========================================

def get_jubel_availability(pub):
    """Describe available Jubel formats."""

    formats = []

    if pub.get("jubel_pints") is True:
        formats.append("Draught")

    if pub.get("jubel_cans") is True:
        formats.append("Cans")

    return " · ".join(formats) if formats else "Format unknown"


def get_pub_features(pub):
    """Return all confirmed pub features."""

    features = []

    if pub.get("jubel") is True:

        if pub.get("jubel_pints") is True:
            features.append("🍑 Jubel Draught")

        if pub.get("jubel_cans") is True:
            features.append("🍑 Jubel Cans")

        if (
            pub.get("jubel_pints") is not True
            and pub.get("jubel_cans") is not True
        ):
            features.append("🍑 Jubel")

    feature_labels = {
        "beer_garden": "🌳 Beer Garden",
        "outdoor_seating": "☀️ Outdoor Seating",
        "live_sport": "⚽ Live Sport",
        "real_ale": "🍺 Real Ale",
        "real_fire": "🔥 Real Fire",
        "dog_friendly": "🐶 Dog Friendly"
    }

    for field, label in feature_labels.items():

        if pub.get(field) is True:
            features.append(label)

    if str(pub.get("smoking") or "").lower() in [
        "outside",
        "separated"
    ]:
        features.append("🚬 Smoking Outside")

    return features


# ==========================================
# 9. CRAWL GENERATION
# ==========================================

def generate_crawl(pubs, start_lat, start_lon, num_pubs):
    """Generate a nearest-neighbour crawl."""

    remaining = pubs.copy()
    crawl = []

    current_lat = start_lat
    current_lon = start_lon

    for _ in range(min(num_pubs, len(remaining))):

        nearest = min(
            remaining,
            key=lambda pub: calculate_distance(
                current_lat,
                current_lon,
                pub["lat"],
                pub["lon"]
            )
        )

        crawl.append(nearest)
        remaining.remove(nearest)

        current_lat = nearest["lat"]
        current_lon = nearest["lon"]

    return crawl


def find_pubs_between(
    pubs,
    start_lat,
    start_lon,
    end_lat,
    end_lon,
    corridor_width=500
):
    """Find pubs along a straight-line corridor."""

    mean_lat = math.radians(
        (start_lat + end_lat) / 2
    )

    def to_xy(lat, lon):

        x = lon * 111320 * math.cos(mean_lat)
        y = lat * 111320

        return x, y

    sx, sy = to_xy(start_lat, start_lon)
    ex, ey = to_xy(end_lat, end_lon)

    dx = ex - sx
    dy = ey - sy

    length_squared = dx**2 + dy**2

    matching_pubs = []

    for pub in pubs:

        px, py = to_xy(
            pub["lat"],
            pub["lon"]
        )

        if length_squared == 0:
            continue

        t = (
            (px - sx) * dx
            + (py - sy) * dy
        ) / length_squared

        if not 0 <= t <= 1:
            continue

        closest_x = sx + t * dx
        closest_y = sy + t * dy

        distance = math.sqrt(
            (px - closest_x)**2
            + (py - closest_y)**2
        )

        if distance <= corridor_width:

            matching_pubs.append({
                **pub,
                "route_position": t,
                "corridor_distance": distance
            })

    return matching_pubs


def generate_between_crawl(pubs, num_pubs):
    """Select pubs distributed between two locations."""

    if not pubs:
        return []

    count = min(num_pubs, len(pubs))

    remaining = pubs.copy()
    selected = []

    if count == 1:
        return [
            min(
                remaining,
                key=lambda p: abs(
                    p["route_position"] - 0.5
                )
            )
        ]

    for i in range(count):

        target = (i + 1) / (count + 1)

        nearest = min(
            remaining,
            key=lambda p: (
                abs(p["route_position"] - target),
                p["corridor_distance"]
            )
        )

        selected.append(nearest)
        remaining.remove(nearest)

    selected.sort(
        key=lambda p: p["route_position"]
    )

    return selected


# ==========================================
# 10. PLANNING PANEL
# ==========================================

with st.expander(
    "Plan & customise your crawl",
    expanded=True
):

    planning_mode = st.segmented_control(
        "Planning mode",
        ["Explore an Area", "Start to Finish"],
        default="Explore an Area",
        label_visibility="collapsed"
    )

    if planning_mode is None:
        planning_mode = "Explore an Area"

    st.write("")

    # --------------------------------------
    # EXPLORE MODE
    # --------------------------------------

    if planning_mode == "Explore an Area":

        col1, col2 = st.columns(2)

        with col1:

            region = st.selectbox(
                "Region",
                list(regions.keys()),
                key="explore_region"
            )

        with col2:

            area = st.selectbox(
                "Neighbourhood",
                regions[region],
                key="explore_area"
            )

        lat, lon = areas[area]

    # --------------------------------------
    # START TO FINISH MODE
    # --------------------------------------

    else:

        col1, col2 = st.columns(2)

        with col1:

            start_region = st.selectbox(
                "Starting region",
                list(regions.keys()),
                key="start_region"
            )

            start_area = st.selectbox(
                "Start",
                regions[start_region],
                key="start_area"
            )

        with col2:

            end_region = st.selectbox(
                "Finishing region",
                list(regions.keys()),
                key="end_region"
            )

            end_area = st.selectbox(
                "Finish",
                regions[end_region],
                key="end_area"
            )

        area = start_area

        lat, lon = areas[start_area]
        end_lat, end_lon = areas[end_area]

    # --------------------------------------
    # SHARED CONTROLS
    # --------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        num_pubs = st.slider(
            "Number of stops",
            min_value=2,
            max_value=10,
            value=5
        )

    with col2:

        radius = st.slider(
            "Search radius (metres)",
            min_value=300,
            max_value=2500,
            value=1000,
            step=100
        )

    with col3:

        show_other_pubs = st.toggle(
            "Show alternative pubs",
            value=True
        )


# ==========================================
# 11. ADVANCED FILTERS
# ==========================================

with st.expander(
    "✨ Pub preferences",
    expanded=False
):

    st.caption(
        "Select the features your pubs must have."
    )

    selected_features = st.multiselect(
        "Pub features",
        options=list(FEATURE_OPTIONS.keys()),
        placeholder="Choose your preferences...",
        label_visibility="collapsed"
    )

    st.caption(
        "Only pubs with confirmed matching features "
        "will be included."
    )


active_filters = tuple(
    FEATURE_OPTIONS[feature]
    for feature in selected_features
)


if active_filters:

    st.caption(
        "Active filters: "
        + " · ".join(selected_features)
    )

else:

    st.caption("Showing all pubs")


# ==========================================
# 12. LOAD AND FILTER PUBS
# ==========================================

try:

    file_modified = MASTER_FILE.stat().st_mtime_ns

    master_data = load_master_data(file_modified)

    if planning_mode == "Explore an Area":

        pubs = get_master_pubs(
            master_data,
            lat,
            lon,
            radius,
            active_filters
        )

    else:

        mid_lat = (lat + end_lat) / 2
        mid_lon = (lon + end_lon) / 2

        journey_distance = calculate_distance(
            lat,
            lon,
            end_lat,
            end_lon
        )

        search_radius = (
            journey_distance / 2 + radius
        )

        all_pubs = get_master_pubs(
            master_data,
            mid_lat,
            mid_lon,
            search_radius,
            active_filters
        )

        pubs = find_pubs_between(
            all_pubs,
            lat,
            lon,
            end_lat,
            end_lon,
            corridor_width=radius
        )

except (
    FileNotFoundError,
    ValueError,
    KeyError,
    TypeError,
    json.JSONDecodeError
) as e:

    st.error(
        f"Unable to load master pub data: {e}"
    )

    st.stop()


# ==========================================
# 13. HANDLE EMPTY RESULTS
# ==========================================

if not pubs:

    st.warning(
        "No pubs match your current search. "
        "Try increasing the radius or removing a filter."
    )

    st.stop()


st.caption(
    f"{len(pubs)} matching pubs found"
)


# ==========================================
# 14. GENERATE AND REMEMBER CRAWL
# ==========================================

if planning_mode == "Explore an Area":

    st.markdown("#### Starting point")

    pub_options = {
        (
            f"{pub['name']} "
            f"({pub['lat']:.5f}, {pub['lon']:.5f}) "
            f"[{get_pub_id(pub)}]"
        ): pub
        for pub in pubs
    }

    starting_option = st.selectbox(
        "Where would you like to start?",
        ["Neighbourhood centre"]
        + list(pub_options.keys())
    )

    settings_key = (
        planning_mode,
        area,
        radius,
        num_pubs,
        active_filters,
        starting_option,
        file_modified
    )

else:

    settings_key = (
        planning_mode,
        start_area,
        end_area,
        radius,
        num_pubs,
        active_filters,
        file_modified
    )


# Generate a new crawl only when settings change
if st.session_state.get("crawl_settings") != settings_key:

    if planning_mode == "Explore an Area":

        if starting_option == "Neighbourhood centre":

            selected_pubs = generate_crawl(
                pubs,
                lat,
                lon,
                num_pubs
            )

        else:

            starting_pub = pub_options[starting_option]

            remaining_pubs = [
                pub for pub in pubs
                if get_pub_id(pub) != get_pub_id(starting_pub)
            ]

            selected_pubs = [starting_pub]

            selected_pubs += generate_crawl(
                remaining_pubs,
                starting_pub["lat"],
                starting_pub["lon"],
                num_pubs - 1
            )

    else:

        selected_pubs = generate_between_crawl(
            pubs,
            num_pubs
        )

    st.session_state["selected_pubs"] = selected_pubs
    st.session_state["crawl_settings"] = settings_key

    # Clear previous map selections
    st.session_state["map_selected_pub_id"] = None
    st.session_state["last_map_click"] = None

else:

    selected_pubs = st.session_state["selected_pubs"]


# ==========================================
# 15. PREPARE MAP DATA
# ==========================================

selected_ids = {
    get_pub_id(pub)
    for pub in selected_pubs
}

other_pubs = [
    pub for pub in pubs
    if get_pub_id(pub) not in selected_ids
]

# Limit map markers for better performance
MAX_ALTERNATIVE_MARKERS = 150

visible_other_pubs = (
    other_pubs[:MAX_ALTERNATIVE_MARKERS]
    if show_other_pubs
    else []
)


# ==========================================
# 16. CREATE MAP
# ==========================================

m = folium.Map(
    location=[lat, lon],
    zoom_start=15,
    tiles="OpenStreetMap",
    zoom_control=True
)


# ------------------------------------------
# AVAILABLE PUBS (BLUE)
# ------------------------------------------

for pub in visible_other_pubs:

    popup_text = html.escape(pub["name"])

    if pub.get("jubel") is True:

        popup_text += (
            " | "
            + html.escape(get_jubel_availability(pub))
        )

    folium.Marker(
        location=[pub["lat"], pub["lon"]],
        popup=popup_text,
        tooltip=f"Available: {pub['name']}",
        icon=folium.Icon(
            color="blue",
            icon="glass"
        )
    ).add_to(m)


# ------------------------------------------
# SELECTED PUBS (GREEN)
# ------------------------------------------

for i, pub in enumerate(selected_pubs, start=1):

    popup_text = (
        f"Stop {i}: "
        + html.escape(pub["name"])
    )

    if pub.get("jubel") is True:

        popup_text += (
            " | "
            + html.escape(get_jubel_availability(pub))
        )

    folium.Marker(
        location=[pub["lat"], pub["lon"]],
        popup=popup_text,
        tooltip=f"Stop {i}: {pub['name']}",
        icon=folium.Icon(
            color="green",
            icon="glass"
        )
    ).add_to(m)


# ------------------------------------------
# ROUTE POINTS
# ------------------------------------------

route_points = [
    [pub["lat"], pub["lon"]]
    for pub in selected_pubs
]


if planning_mode == "Start to Finish":

    folium.Marker(
        location=[lat, lon],
        tooltip=f"Start: {start_area}",
        icon=folium.Icon(
            color="darkgreen",
            icon="play"
        )
    ).add_to(m)

    folium.Marker(
        location=[end_lat, end_lon],
        tooltip=f"Finish: {end_area}",
        icon=folium.Icon(
            color="red",
            icon="flag"
        )
    ).add_to(m)

    route_points = (
        [[lat, lon]]
        + route_points
        + [[end_lat, end_lon]]
    )


# ------------------------------------------
# DRAW APPROXIMATE ROUTE
# ------------------------------------------

if len(route_points) >= 2:

    folium.PolyLine(
        locations=route_points,
        color="orange",
        weight=4,
        dash_array="5, 10",
        tooltip="Approximate straight-line route"
    ).add_to(m)


m.fit_bounds(route_points)


# ==========================================
# 17. DISPLAY MAP
# ==========================================

st.markdown(
    "🟢 **Your crawl** &nbsp;&nbsp; "
    "🔵 **Available pubs** &nbsp;&nbsp; "
    "🟠 **Approximate route**"
)

if show_other_pubs and len(other_pubs) > MAX_ALTERNATIVE_MARKERS:

    st.caption(
        f"Showing the closest {MAX_ALTERNATIVE_MARKERS} "
        f"of {len(other_pubs)} alternative pubs."
    )


# Use a different map key when planning settings change
map_key_hash = hashlib.md5(
    repr(settings_key).encode("utf-8")
).hexdigest()[:12]

map_data = st_folium(
    m,
    width=None,
    height=550,
    returned_objects=["last_object_clicked"],
    key=f"pub_crawl_map_{map_key_hash}"
)


# ==========================================
# 18. CLICK TO SWAP
# ==========================================

st.subheader("Swap a Pub from the Map")

if "map_selected_pub_id" not in st.session_state:
    st.session_state["map_selected_pub_id"] = None

if "last_map_click" not in st.session_state:
    st.session_state["last_map_click"] = None


clicked = (
    map_data.get("last_object_clicked")
    if map_data
    else None
)


if clicked and show_other_pubs and visible_other_pubs:

    click_lat = clicked.get("lat")
    click_lon = clicked.get("lng")

    if click_lat is not None and click_lon is not None:

        click_signature = (
            round(click_lat, 7),
            round(click_lon, 7)
        )

        if click_signature != st.session_state["last_map_click"]:

            st.session_state["last_map_click"] = click_signature

            nearest_pub = min(
                visible_other_pubs,
                key=lambda pub: calculate_distance(
                    click_lat,
                    click_lon,
                    pub["lat"],
                    pub["lon"]
                )
            )

            distance = calculate_distance(
                click_lat,
                click_lon,
                nearest_pub["lat"],
                nearest_pub["lon"]
            )

            if distance <= 20:

                st.session_state["map_selected_pub_id"] = (
                    get_pub_id(nearest_pub)
                )

            else:

                st.session_state["map_selected_pub_id"] = None


# Find selected replacement in current alternatives
selected_replacement = next(
    (
        pub for pub in visible_other_pubs
        if get_pub_id(pub)
        == st.session_state["map_selected_pub_id"]
    ),
    None
)


if selected_replacement:

    st.success(
        f"Selected: {selected_replacement['name']}"
    )

    if selected_replacement.get("jubel") is True:

        st.caption(
            "🍑 Jubel available: "
            + get_jubel_availability(selected_replacement)
        )

    stop_to_replace = st.selectbox(
        "Which stop would you like to replace?",
        range(len(selected_pubs)),
        format_func=lambda i: (
            f"Stop {i + 1}: {selected_pubs[i]['name']}"
        ),
        key="map_swap_stop"
    )

    if st.button(
        "Swap into Crawl",
        type="primary"
    ):

        updated_pubs = selected_pubs.copy()

        updated_pubs[stop_to_replace] = selected_replacement

        st.session_state["selected_pubs"] = updated_pubs

        st.session_state["map_selected_pub_id"] = None

        st.rerun()

else:

    st.info(
        "Click a blue pub marker to choose a replacement."
    )


# ==========================================
# 19. CRAWL SUMMARY
# ==========================================

st.subheader("The Crawl...")


# Calculate approximate distance
total_distance = 0

for i in range(len(route_points) - 1):

    current = route_points[i]
    next_point = route_points[i + 1]

    total_distance += calculate_distance(
        current[0],
        current[1],
        next_point[0],
        next_point[1]
    )


st.markdown(
    f"""
    <div class="route-summary">
        <div class="route-label">
            Approximate straight-line distance
        </div>
        <div class="route-distance">
            {total_distance / 1000:.2f} km
        </div>
        <hr class="route-divider">
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 20. DISPLAY PUB CARDS
# ==========================================

for i, pub in enumerate(selected_pubs, start=1):

    with st.container(border=True):

        st.markdown(
            f"### {i:02d}. {pub['name']}"
        )

        # Confirmed features
        features = get_pub_features(pub)

        if features:

            st.markdown(
                " · ".join(features)
            )

        else:

            st.caption(
                "No additional features recorded"
            )

        # Opening hours
        opening_hours = pub.get("opening_hours")

        if opening_hours:

            st.caption(
                f"🕒 Opening hours: {opening_hours}"
            )

        else:

            st.caption(
                "🕒 Opening hours not available"
            )


# ==========================================
# 21. FOOTER
# ==========================================

st.caption(
    "CRAWL. uses OpenStreetMap and locally stored "
    "pub information. Routes are straight-line "
    "approximations, not pedestrian directions. "
    "Pub features and opening hours may be incomplete."
)