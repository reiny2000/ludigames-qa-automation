"""Common behaviour shared by every page object."""
from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def dismiss_cookie_banner(self):
        """Close the Didomi cookie consent banner if it is shown.

        The banner is an overlay that intercepts clicks, so every page that
        needs interaction must get rid of it first. It only appears once per
        browser context, hence the short timeout + best-effort try/except.
        """
        try:
            agree = self.page.locator("#didomi-notice-agree-button")
            agree.wait_for(state="visible", timeout=5000)
            agree.click()
            self.page.wait_for_timeout(500)
        except Exception:
            # Banner already handled (or not rendered) — nothing to do.
            pass
