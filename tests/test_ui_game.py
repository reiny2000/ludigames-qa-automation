"""Browser check that bridges the API and the UI.

We take a real game straight from the catalogue API and confirm its detail
page actually opens and is playable. This is the end-to-end promise of the
portal: a game that exists in the data must be reachable and embeddable.
"""
import pytest
from playwright.sync_api import expect

from pages.game_page import GamePage


@pytest.mark.ui
def test_catalogue_game_opens_and_is_playable(page, games):
    """Scenario: a game from the API opens on a working, playable detail page."""
    game_data = games[0]
    product_id = game_data["product_id"]

    game = GamePage(page).open(product_id)

    # Correct page (not a 404 / error fallback).
    expect(page).to_have_title("Ludigames | Game Page")

    # The game must be embeddable and/or offer a way to play it.
    has_frame = game.game_frames.count() >= 1
    has_play = game.play_button.count() >= 1
    assert has_frame or has_play, (
        f"game '{game_data['name']}' (pID={product_id}) page has no iframe or play control"
    )
