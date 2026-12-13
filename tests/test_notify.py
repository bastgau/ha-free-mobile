"""Tests for the Free Mobile notify entity."""

from unittest.mock import MagicMock

from freesms import FreeResponse
import pytest
from pytest_homeassistant.common import MockConfigEntry
from requests.exceptions import ConnectionError as RequestsConnectionError

from homeassistant.components.notify import ATTR_MESSAGE, DOMAIN as NOTIFY_DOMAIN, SERVICE_SEND_MESSAGE
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr

from .conftest import DOMAIN

ENTITY_ID = "notify.bastien"


@pytest.fixture(autouse=True)
async def setup_integration(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_free_client: MagicMock,
) -> None:
    """Set up the integration with one line."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()


async def send(hass: HomeAssistant, message: str = "Hello") -> None:
    """Call notify.send_message on the entity of the line with the given message."""
    await hass.services.async_call(
        NOTIFY_DOMAIN,
        SERVICE_SEND_MESSAGE,
        {ATTR_ENTITY_ID: ENTITY_ID, ATTR_MESSAGE: message},
        blocking=True,
    )


async def test_send_message(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_free_client: MagicMock,
    device_registry: dr.DeviceRegistry,
) -> None:
    """The entity of the line, on a device named after the entry, sends the message as an SMS."""
    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, mock_config_entry.entry_id), mock_config_entry.entry_id
    )
    assert device is not None
    assert device.name == "Bastien"

    await send(hass)

    mock_free_client.send_sms.assert_called_once_with("Hello", timeout=10)
    state = hass.states.get(ENTITY_ID)
    assert state is not None
    assert state.state != STATE_UNKNOWN


async def test_send_message_removes_refused_emojis(
    hass: HomeAssistant,
    mock_free_client: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The emojis that Free Mobile refuses are removed from the SMS, with a warning that names them."""
    await send(hass, "Alarme 🚨 ✅")

    mock_free_client.send_sms.assert_called_once_with("Alarme  ✅", timeout=10)
    assert "they were removed from the SMS: 🚨" in caplog.text


async def test_send_message_only_refused_emojis(hass: HomeAssistant, mock_free_client: MagicMock) -> None:
    """A message left empty once the refused emojis are removed is not sent."""
    with pytest.raises(HomeAssistantError) as exc_info:
        await send(hass, "🚨 🔥")

    assert exc_info.value.translation_domain == DOMAIN
    assert exc_info.value.translation_key == "only_refused_emojis"
    mock_free_client.send_sms.assert_not_called()


@pytest.mark.parametrize(
    ("outcome", "translation_key", "reauth"),
    [
        (FreeResponse(400), "missing_parameter", False),
        (FreeResponse(402), "too_many_sms", False),
        (FreeResponse(403), "access_denied", True),
        (FreeResponse(500), "server_error", False),
        (FreeResponse(418), "unexpected_status", False),
        (RequestsConnectionError(), "cannot_connect", False),
    ],
)
async def test_send_message_error(
    hass: HomeAssistant,
    mock_free_client: MagicMock,
    outcome: FreeResponse | Exception,
    translation_key: str,
    reauth: bool,
) -> None:
    """An error is raised with its translated message; a refused API key also starts a reauthentication."""
    if isinstance(outcome, Exception):
        mock_free_client.send_sms.side_effect = outcome
    else:
        mock_free_client.send_sms.return_value = outcome

    with pytest.raises(HomeAssistantError) as exc_info:
        await send(hass)

    assert exc_info.value.translation_domain == DOMAIN
    assert exc_info.value.translation_key == translation_key
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [flow["context"]["source"] for flow in flows] == (["reauth"] if reauth else [])
