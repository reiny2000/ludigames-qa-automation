# Ludigames — QA Automation Suite

Automated UI + API tests for **[play.ludigames.com](https://play.ludigames.com)**, a free online
gaming portal by Gameloft.

Built for the *Builders Lab — "Automate the Fun"* challenge. The suite covers **10 scenarios**
(6 API + 4 UI) using **Python + pytest + Playwright**.

> **TL;DR for a busy reviewer**
> ```bash
> python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
> pip install -r requirements.txt
> playwright install chromium
> pytest
> ```

---

## How I approached it

I started by *using the site*, then looked at how it is actually built (page source + a real
browser session). Two findings shaped the whole suite:

1. **The entire portal is powered by one JSON endpoint** —
   `GET /ludiapi/gamelist.php` returns the full catalogue (430 games). The homepage rails,
   search and game pages are all rendered client-side from this. So the **single highest-value
   thing to test is that endpoint**: if it is slow or its data has holes, the user-facing site
   breaks in ways that are painful to debug from the UI alone.
2. **The site is a React SPA behind Cloudflare.** Cards/rails hydrate from `<template>` nodes, and
   requests without a browser-like `User-Agent` get a `403`. The UI tests therefore drive a **real
   Chromium browser**, dismiss the cookie-consent overlay, and assert on what a user actually sees.

I then picked scenarios around the question *"what would be embarrassing if it broke?"* — a blank
homepage, broken search, dead game pages, or missing thumbnails.

---

## Scenarios & why I chose them

### API checks — `tests/test_api_gamelist.py`
| # | Scenario | Why it matters |
|---|----------|----------------|
| 1 | Catalogue API returns **HTTP 200 within 5 s** | The whole site is built from this response; if it's slow or down, the homepage is empty. |
| 2 | Response is a **valid JSON envelope** (`httpStatus: 200`, non-empty `data` list) | Guards against the backend returning an error page / malformed payload. |
| 3 | **Every game has the required fields** (`game_id`, `name`, `product_key`, `categories`, `assets.icons`) | A game missing a name or icon shows up as a broken card. The test reports *all* offenders, not just the first. |
| 4 | **`game_id` values are unique** | Duplicate ids corrupt routing and client-side state. |
| 5 | **Every game is categorised** + the headline categories exist (`Action`, `Sport`, `Puzzle`) | Categories drive the homepage rails; an orphaned or mis-named category empties a section. |
| 6 | A **sample of game thumbnails actually load** (real HTTP request, must return an image) | Broken thumbnails are the most visible bug on a games portal. |

### UI checks (real browser) — `tests/test_ui_homepage.py`, `tests/test_ui_game.py`
| # | Scenario | Why it matters |
|---|----------|----------------|
| 7 | Homepage **loads with the correct title** | Cheapest smoke test — catches "site down" / wrong build deployed. |
| 8 | Homepage shows **category sections (Sport/Action/Racing) and is populated with game cards** | The challenge's Example 1 — proves the catalogue rendered and the page isn't an empty shell. |
| 9 | **Search returns relevant results** (search `2048` → results contain `2048`) | Search is a core path; a broken search hides the whole catalogue. Asserts *relevance*, not just "something came back". |
| 10 | A **real game from the API opens on a playable detail page** (iframe / play control present) | End-to-end bridge: a game that exists in the data must be reachable and embeddable. |

> Scenarios **6** and **10** go a step further than the examples: #6 follows real asset URLs to catch
> broken images, and #10 feeds a `product_id` straight from the API into the UI to prove the data and
> the front-end agree.

---

## Tech stack

| Tool | Role |
|------|------|
| **pytest** | Test runner, fixtures, readable assertions |
| **Playwright** (Chromium) | Drives a real browser for the UI scenarios |
| **requests** | Plain HTTP client for the API scenarios |
| **pytest-html** | Self-contained HTML report (`report.html`) |

A light **Page Object Model** (`pages/`) keeps selectors out of the tests, so a future change to the
site is fixed in one place.

---

## Setup & run

**Requirements:** Python 3.9+ (developed on 3.14) and an internet connection (tests run against the live site).

### 1. Create a virtual environment & install dependencies

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Run the tests
```bash
pytest                       # run everything
```

Useful variations:
```bash
pytest -m api                # only the API scenarios (no browser needed)
pytest -m ui                 # only the browser scenarios
pytest --headed              # watch the UI tests run in a visible browser
pytest --html=report.html --self-contained-html   # generate the HTML report
```

---

## 📊 Test results

All 10 scenarios pass:

![Passing test report](docs/test-report.png)

```text
collected 10 items

tests/test_api_gamelist.py::test_gamelist_responds_200_within_budget PASSED              [ 10%]
tests/test_api_gamelist.py::test_gamelist_returns_valid_json_envelope PASSED             [ 20%]
tests/test_api_gamelist.py::test_every_game_has_required_fields PASSED                   [ 30%]
tests/test_api_gamelist.py::test_game_ids_are_unique PASSED                              [ 40%]
tests/test_api_gamelist.py::test_every_game_has_at_least_one_category_and_known_ones_exist PASSED [ 50%]
tests/test_api_gamelist.py::test_game_icon_assets_are_reachable PASSED                   [ 60%]
tests/test_ui_game.py::test_catalogue_game_opens_and_is_playable[chromium] PASSED        [ 70%]
tests/test_ui_homepage.py::test_homepage_loads_with_expected_title[chromium] PASSED      [ 80%]
tests/test_ui_homepage.py::test_homepage_shows_category_sections_and_game_cards[chromium] PASSED [ 90%]
tests/test_ui_homepage.py::test_search_returns_relevant_results[chromium] PASSED         [100%]

============================= 10 passed in ~27s =============================
```

---

## Notes & interesting findings

While exploring I noticed a few things a QA engineer would flag:

- **`gamelist.php` returns JSON but with `Content-Type: text/html`.** It works because clients
  sniff the body, but it's technically incorrect and worth a ticket.
- **Cloudflare returns `403` without a browser `User-Agent`.** The suite sets a realistic UA in
  `utils/config.py` so this never causes a false failure.
- **The homepage rails hydrate from `<template>` elements**, so the empty `.sport-carousel`
  wrappers contain no cards in the DOM. Scenario #8 therefore asserts on the visible category
  *labels* + the visible game cards rather than on a fragile internal rail structure.

## Possible next steps
- Run the suite in CI (GitHub Actions) on every push.
- Add cross-browser runs (`--browser firefox --browser webkit`).
- Mock the catalogue API to test how the UI degrades when the backend fails.
