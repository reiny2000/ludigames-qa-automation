"""Browser checks for the things a visitor sees first: the homepage + search."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.search_page import SearchPage
from utils import config


@pytest.mark.ui
def test_homepage_loads_with_expected_title(page):
    """Scenario: the homepage opens and is the right page.

    The cheapest possible smoke test — if this fails, the site is down or
    a deploy shipped the wrong build.
    """
    HomePage(page).open()
    expect(page).to_have_title(config.EXPECTED_TITLE)


@pytest.mark.ui
def test_homepage_shows_category_sections_and_game_cards(page):
    """Scenario: the homepage shows category sections, each populated with games.

    Mirrors the challenge's Example 1. We assert (a) the headline category
    sections Sport / Action / Racing are visible, and (b) the page renders a
    healthy number of clickable game cards. Together that proves the catalogue
    loaded and the homepage is not an empty shell.
    """
    home = HomePage(page).open()

    for label in HomePage.CATEGORY_LABELS:
        assert home.category_section_is_visible(label), (
            f"category section '{label}' is not visible on the homepage"
        )

    card_count = home.game_card_links.count()
    assert card_count >= 10, f"expected a populated homepage, found {card_count} game cards"
    expect(home.game_card_links.first).to_be_visible()


@pytest.mark.ui
def test_search_returns_relevant_results(page):
    """Scenario: searching a known title returns matching games.

    Search is a core path on any portal; a broken search hides the whole
    catalogue. We search a well-known title and verify the results are
    relevant (contain the query), not just that *something* came back.
    """
    search = SearchPage(page).open()
    search.search("2048")

    titles = search.result_titles()
    assert len(titles) >= 1, "search returned no results for '2048'"
    assert any("2048" in t for t in titles), f"results not relevant to '2048': {titles}"
