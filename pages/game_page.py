"""Page object for a single game detail page (/game.html?pID=<product_id>)."""
from playwright.sync_api import Page

from pages.base_page import BasePage
from utils import config


class GamePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.play_button = page.locator(
            ".play-game, .game-play, a:has-text('Play'), button:has-text('Play')"
        ).first
        # The actual game is embedded in an <iframe>.
        self.game_frames = page.locator("iframe")

    def open(self, product_id):
        url = config.GAME_DETAIL_URL.format(pid=product_id)
        self.page.goto(url, wait_until="domcontentloaded", timeout=45000)
        self.page.wait_for_timeout(3000)
        self.dismiss_cookie_banner()
        return self
