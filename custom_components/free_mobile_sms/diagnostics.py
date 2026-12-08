"""Diagnostics of the Free Mobile SMS integration."""

from typing import Any

from homeassistant.components.diagnostics import REDACTED
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_USERNAME
from homeassistant.core import HomeAssistant

from . import FreeMobileConfigEntry

MASKED_DIGITS = 6


def mask_username(username: str) -> str:
    """Mask the first digits of the login, so that a line can be told apart without being identified.

    Args:
        username (str): Free Mobile subscriber login.

    Returns:
        str: The login with its first six characters replaced by asterisks.

    """
    return "*" * min(len(username), MASKED_DIGITS) + username[MASKED_DIGITS:]


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,  # noqa: ARG001
    entry: FreeMobileConfigEntry,
) -> dict[str, Any]:
    """Return the diagnostics of a config entry, without the API key and with a masked login.

    Args:
        hass (HomeAssistant): Home Assistant instance.
        entry (FreeMobileConfigEntry): Config entry of one Free Mobile line.

    Returns:
        dict[str, Any]: The entry data, with the login masked and the API key redacted.

    """
    return {
        "data": {
            **entry.data,
            CONF_USERNAME: mask_username(entry.data[CONF_USERNAME]),
            CONF_ACCESS_TOKEN: REDACTED,
        },
    }
