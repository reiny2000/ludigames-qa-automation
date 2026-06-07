"""Shared pytest fixtures.

`page`, `browser`, etc. come from the pytest-playwright plugin; here we only
tweak the browser context (so Cloudflare sees a real User-Agent) and expose a
ready-to-use `requests` session for the API tests.
"""
import pytest
import requests

from utils import config


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Give every browser context a realistic UA + a desktop viewport.

    Without a browser-like User-Agent the site (behind Cloudflare) can answer
    with 403, which would make the UI tests fail for the wrong reason.
    """
    return {
        **browser_context_args,
        "user_agent": config.USER_AGENT,
        "locale": "en-US",
        "viewport": {"width": 1366, "height": 900},
    }


@pytest.fixture(scope="session")
def api_session():
    """A shared HTTP session reused by all API tests."""
    session = requests.Session()
    session.headers.update({"User-Agent": config.USER_AGENT})
    yield session
    session.close()


@pytest.fixture(scope="session")
def gamelist(api_session):
    """Fetch the catalogue JSON once and share it across every test.

    Lives in conftest (not the API test file) because the UI tests also use
    real catalogue data — e.g. opening a game page by a real product_id.
    """
    resp = api_session.get(config.GAMELIST_API, timeout=config.API_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


@pytest.fixture(scope="session")
def games(gamelist):
    """The list of game objects from the catalogue."""
    return gamelist["data"]
