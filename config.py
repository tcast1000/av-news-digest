"""
Configuration: search queries and display labels for each news section.
Google News RSS base URL does not require an API key.
"""

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

# Number of articles to include per section
ARTICLES_PER_SECTION = 6

# --- Section definitions ---
# Each entry: (section_id, display_label, rss_query, accent_color)

TRENDING_SECTION = {
    "id": "trending",
    "label": "Trending: Autonomous Vehicles",
    "query": "autonomous+vehicles+OR+self-driving+cars+OR+AV+technology+OR+robotaxi",
    "color": "#1a1a2e",
}

COMPANY_SECTIONS = [
    {
        "id": "waymo",
        "label": "Waymo (Alphabet / Google)",
        "query": "Waymo+autonomous+OR+Waymo+robotaxi+OR+Waymo+Alphabet",
        "color": "#0077b6",
    },
    {
        "id": "tesla",
        "label": "Tesla",
        "query": "Tesla+FSD+OR+Tesla+Autopilot+OR+Tesla+autonomous+OR+Tesla+self-driving+OR+Tesla+robotaxi",
        "color": "#e63946",
    },
    {
        "id": "zoox",
        "label": "Zoox (Amazon)",
        "query": "Zoox+autonomous+OR+Zoox+Amazon+OR+Zoox+robotaxi",
        "color": "#f4a261",
    },
    {
        "id": "china",
        "label": "China — Autonomous Vehicle Industry",
        "query": "China+autonomous+vehicles+OR+China+self-driving+OR+Baidu+Apollo+OR+WeRide+OR+Pony.ai+OR+DiDi+autonomous",
        "color": "#e63946",
    },
    {
        "id": "nvidia",
        "label": "NVIDIA",
        "query": "NVIDIA+autonomous+vehicles+OR+NVIDIA+self-driving+OR+NVIDIA+DRIVE+OR+NVIDIA+robotaxi",
        "color": "#76b900",
    },
    {
        "id": "nuro_uber_lucid",
        "label": "Nuro + Uber + Lucid",
        "query": "Nuro+autonomous+OR+Uber+self-driving+OR+Uber+autonomous+OR+Lucid+Motors+autonomous+OR+Lucid+AV",
        "color": "#7b2d8b",
    },
]
