"""Page object for the Ludigames search page (/search.html)."""
from playwright.sync_api import Page

from pages.base_page import BasePage
from utils import config


class SearchPage(BasePage):
    URL = f"{config.BASE_URL}/search.html"

    def __init__(self, page: Page):
        super().__init__(page)
        self.search_input = page.locator("input[name='search']")
        # Each matching game is shown as a link to its detail page.
        self.result_links = page.locator("a[href*='game.html']")

    def open(self):
        self.page.goto(self.URL, wait_until="domcontentloaded", timeout=45000)
        self.page.wait_for_timeout(2000)
        self.dismiss_cookie_banner()
        return self

    def search(self, term: str):
        self.search_input.fill(term)
        self.search_input.press("Enter")
        # Results are rendered client-side; wait for at least one to appear.
        self.result_links.first.wait_for(state="visible", timeout=10000)

    def result_titles(self):
        return [t.strip() for t in self.result_links.all_text_contents() if t.strip()]
