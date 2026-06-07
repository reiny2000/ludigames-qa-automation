"""Page object for the Ludigames homepage."""
from playwright.sync_api import Page

from pages.base_page import BasePage
from utils import config


class HomePage(BasePage):
    # Headline category rails shown on the homepage. The challenge's Example 1
    # explicitly names Sport / Action / Racing, so we anchor on those.
    CATEGORY_LABELS = ["Sport", "Action", "Racing"]

    def __init__(self, page: Page):
        super().__init__(page)
        # Every game card links to /game.html?pID=<product_id>. The ":visible"
        # filter drops the hidden hover "Play" buttons that share the same href,
        # leaving the actual cards the user sees.
        self.game_card_links = page.locator("a[href*='game.html']:visible")
        self.search_link = page.locator("a[href*='search']").first

    def open(self):
        self.page.goto(config.BASE_URL, wait_until="domcontentloaded", timeout=45000)
        self.page.wait_for_timeout(3000)  # let the SPA hydrate + load the rails
        self.dismiss_cookie_banner()
        return self

    def category_section_is_visible(self, label: str) -> bool:
        """True if a category section header with this text is visible.

        The rails hydrate from <template> nodes, so we assert on the visible
        section *label* (e.g. "Sport") rather than the empty wrapper element.
        """
        matches = self.page.get_by_text(label, exact=False)
        return any(matches.nth(i).is_visible() for i in range(matches.count()))

    def go_to_search(self):
        """Open the search page via the header search icon."""
        self.search_link.click()
        self.page.wait_for_load_state("domcontentloaded")
