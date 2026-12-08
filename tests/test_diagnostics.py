"""Tests for the Free Mobile SMS diagnostics."""

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .conftest import ACCESS_TOKEN, DOMAIN


@pytest.mark.parametrize(
    ("username", "masked"),
    [("12345678", "******78"), ("1234", "****")],
)
@pytest.mark.usefixtures("mock_free_client")
async def test_diagnostics(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    username: str,
    masked: str,
) -> None:
    """The first six digits of the login are masked and the API key is redacted."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=username,
        data={CONF_USERNAME: username, CONF_ACCESS_TOKEN: ACCESS_TOKEN},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert await get_diagnostics_for_config_entry(hass, hass_client, entry) == {
        "data": {CONF_USERNAME: masked, CONF_ACCESS_TOKEN: "**REDACTED**"},
    }
