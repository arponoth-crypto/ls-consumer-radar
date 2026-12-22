"""Fixed tag vocabulary shared by triage, the deal list and similarity matching."""

SEGMENTS = [
    "social", "content", "audio", "video", "learning", "kids", "jobs", "skilling",
    "fintech", "credit", "savings", "investing", "banking", "wealth", "insurance",
    "commerce", "quick_commerce", "fashion", "beauty", "grocery", "local", "home_services",
    "health", "wellness", "fitness", "creators", "productivity", "smb", "travel", "food",
    "pets", "astrology", "wedding", "dating", "gaming", "mobility", "parenting",
]
MODEL_TYPES = ["platform", "marketplace", "fintech", "subscription", "ops_service", "owned_retail", "brand", "saas"]
AUDIENCES = ["bharat", "vernacular", "genz", "metro", "global", "kids", "smb", "women", "parents", "creators", "mass"]
FOUNDER_TYPES = ["repeat_exit", "scaled_operator", "investor", "domain_creator", "bigtech", "first_time", "unknown"]
AI_ROLES = ["product", "feature", "none"]
KINDS = ["app_platform", "marketplace", "fintech", "service", "d2c_brand", "incumbent", "government", "foreign", "game", "other"]
STAGES = ["unfunded", "pre_seed", "seed", "series_a", "later", "unknown"]

# What each triage `kind` scores on the rubric's "model" criterion.
KIND_TO_MODEL_POINTS = {
    "app_platform": 10, "marketplace": 10, "fintech": 10, "service": 8,
    "d2c_brand": 0, "incumbent": 10, "government": 0, "foreign": 10, "game": 10, "other": 10,
}
