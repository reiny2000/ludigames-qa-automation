"""Central place for all the constants the tests rely on.

Keeping URLs, the expected page title and timing budgets here means a future
reviewer can retune the suite from a single file instead of hunting through
the test code.
"""

# --- Site under test -------------------------------------------------------
BASE_URL = "https://play.ludigames.com"

# Internal JSON API that powers the whole catalogue (discovered in the page
# source). Despite serving JSON it replies with `Content-Type: text/html`.
GAMELIST_API = f"{BASE_URL}/ludiapi/gamelist.php"

# A game detail page is addressed by its product id, e.g. .../game.html?pID=7282
GAME_DETAIL_URL = BASE_URL + "/game.html?pID={pid}"

EXPECTED_TITLE = "Ludigames | Free Online Games"

# Cloudflare in front of the site rejects requests without a browser-like
# User-Agent, so every HTTP client in the suite reuses this one.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

# --- Timing budgets (seconds) ---------------------------------------------
# Generous enough to avoid flakiness, tight enough to catch a real slowdown.
API_TIMEOUT = 15
API_MAX_RESPONSE_SECONDS = 5.0
