"""Shared fixtures for the Free Mobile tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock, patch

# Imported before any Home Assistant fixture starts, so that Home Assistant finds the
# integration under the repository's custom_components/. pytest-homeassistant enables
# custom integrations by default: no fixture is needed for that.
import custom_components  # noqa: F401  # pylint: disable=unused-import
from freesms import FreeResponse
import pytest
from pytest_homeassistant.common import MockConfigEntry

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_USERNAME

DOMAIN = "free_mobile_sms"
USERNAME = "12345678"
ACCESS_TOKEN = "secret-token"


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Return a Free Mobile config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Bastien",
        unique_id=USERNAME,
        data={CONF_USERNAME: USERNAME, CONF_ACCESS_TOKEN: ACCESS_TOKEN},
    )


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Skip the setup of the entry created by a config flow."""
    with patch("custom_components.free_mobile_sms.async_setup_entry", return_value=True) as mock:
        yield mock


@pytest.fixture
def mock_free_client() -> Generator[MagicMock]:
    """Mock the freesms client: every SMS succeeds unless a test says otherwise."""
    with patch("custom_components.free_mobile_sms.FreeClient", autospec=True) as mock:
        client = mock.return_value
        client.cls = mock
        client.send_sms.return_value = FreeResponse(200)
        yield client
