"""The Free Mobile integration: SMS notifications through the Free Mobile API."""

from freesms import FreeClient

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN

__all__ = ["DOMAIN"]

type FreeMobileConfigEntry = ConfigEntry[FreeClient]

PLATFORMS: list[Platform] = [Platform.NOTIFY]


async def async_setup_entry(hass: HomeAssistant, entry: FreeMobileConfigEntry) -> bool:
    """Set up Free Mobile from a config entry.

    Args:
        hass (HomeAssistant): Home Assistant instance.
        entry (FreeMobileConfigEntry): Config entry of one Free Mobile line.

    Returns:
        bool: True once the notify platform is set up.

    """
    entry.runtime_data = FreeClient(entry.data[CONF_USERNAME], entry.data[CONF_ACCESS_TOKEN])
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FreeMobileConfigEntry) -> bool:
    """Unload a config entry.

    Args:
        hass (HomeAssistant): Home Assistant instance.
        entry (FreeMobileConfigEntry): Config entry of one Free Mobile line.

    Returns:
        bool: True when the platforms are unloaded.

    """
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
