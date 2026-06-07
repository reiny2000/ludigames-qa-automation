"""API checks against the catalogue endpoint that powers the whole portal.

Endpoint: GET /ludiapi/gamelist.php -> JSON envelope { httpStatus, data: [...] }

Why this endpoint? Every screen on the site (homepage rails, search, game
pages) is built from this single response. If it is slow, malformed, or has
holes in the data, the user-facing site breaks in ways that are hard to debug
from the UI. Testing it directly is the fastest, most stable safety net.
"""
import time

import pytest

from utils import config

REQUIRED_FIELDS = ["game_id", "name", "product_key", "categories", "assets"]

# `gamelist` and `games` fixtures live in conftest.py (shared with UI tests).


@pytest.mark.api
def test_gamelist_responds_200_within_budget(api_session):
    """Scenario: the catalogue API answers 200 quickly.

    A slow or failing catalogue means an empty/blank homepage for the user.
    """
    start = time.perf_counter()
    resp = api_session.get(config.GAMELIST_API, timeout=config.API_TIMEOUT)
    elapsed = time.perf_counter() - start

    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    assert elapsed < config.API_MAX_RESPONSE_SECONDS, (
        f"Catalogue took {elapsed:.2f}s (budget {config.API_MAX_RESPONSE_SECONDS}s)"
    )


@pytest.mark.api
def test_gamelist_returns_valid_json_envelope(gamelist):
    """Scenario: the response is well-formed JSON with a populated catalogue."""
    assert gamelist.get("httpStatus") == 200, "envelope httpStatus is not 200"
    assert isinstance(gamelist.get("data"), list), "'data' is not a list"
    assert len(gamelist["data"]) > 0, "catalogue is empty"


@pytest.mark.api
def test_every_game_has_required_fields(games):
    """Scenario: no game is missing the fields the UI needs to render it.

    A game without a name / icon / category would show up as a broken card.
    We collect *all* offenders so one run tells you the full extent of a bug.
    """
    problems = []
    for g in games:
        for field in REQUIRED_FIELDS:
            if not g.get(field):
                problems.append(f"game_id={g.get('game_id')} missing '{field}'")
        if g.get("assets") and not g["assets"].get("icons"):
            problems.append(f"game_id={g.get('game_id')} has no icons")

    assert not problems, f"{len(problems)} field problem(s): " + "; ".join(problems[:10])


@pytest.mark.api
def test_game_ids_are_unique(games):
    """Scenario: every game has a unique id (duplicates corrupt routing/state)."""
    ids = [g["game_id"] for g in games]
    duplicates = {i for i in ids if ids.count(i) > 1}
    assert not duplicates, f"duplicate game_id(s): {sorted(duplicates)}"


@pytest.mark.api
def test_every_game_has_at_least_one_category_and_known_ones_exist(games):
    """Scenario: games are categorised, and the headline categories exist.

    Categorisation drives the homepage rails (Sport, Action, ...). We check
    both that no game is orphaned and that recognisable categories are present.
    """
    uncategorised = [g["game_id"] for g in games if not g.get("categories")]
    assert not uncategorised, f"games with no category: {uncategorised[:10]}"

    all_categories = {
        c["name"]
        for g in games
        for c in g.get("categories", {}).values()
    }
    for expected in ["Action", "Sport", "Puzzle"]:
        assert expected in all_categories, (
            f"expected category '{expected}' not found. Got e.g. {sorted(all_categories)[:15]}"
        )


@pytest.mark.api
def test_game_icon_assets_are_reachable(api_session, games):
    """Scenario: a sample of game thumbnails actually load (no broken images).

    Broken thumbnails are the most visible kind of bug on a games portal, so
    we follow a handful of real icon URLs and confirm they return an image.
    """
    sample = games[:5]
    broken = []
    for g in sample:
        icon_url = g["assets"]["icons"][0]["url"]
        try:
            r = api_session.get(icon_url, timeout=config.API_TIMEOUT, stream=True)
            content_type = r.headers.get("Content-Type", "")
            r.close()
            if r.status_code != 200 or not content_type.startswith("image"):
                broken.append(f"{g['name']}: {r.status_code} {content_type}")
        except Exception as exc:  # network error => treat as broken
            broken.append(f"{g['name']}: {exc}")

    assert not broken, "unreachable/!image icons: " + "; ".join(broken)
