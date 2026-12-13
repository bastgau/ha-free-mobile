"""Free Mobile notify entity."""

from http import HTTPStatus
import logging
from typing import TYPE_CHECKING, cast, override

from freesms import FreeClient
from requests.exceptions import RequestException

from homeassistant.components.notify import NotifyEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FreeMobileConfigEntry
from .const import DOMAIN
from .emojis import remove_refused_emojis

if TYPE_CHECKING:
    from freesms import FreeResponse

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1

# Error status codes of the SMS API (those the core integration handles), mapped to translation keys.
ERRORS: dict[int, str] = {
    HTTPStatus.BAD_REQUEST: "missing_parameter",
    HTTPStatus.PAYMENT_REQUIRED: "too_many_sms",
    HTTPStatus.FORBIDDEN: "access_denied",
    HTTPStatus.INTERNAL_SERVER_ERROR: "server_error",
}


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: FreeMobileConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the notify entity of a Free Mobile line.

    Args:
        hass (HomeAssistant): Home Assistant instance.
        entry (FreeMobileConfigEntry): Config entry of one Free Mobile line.
        async_add_entities (AddConfigEntryEntitiesCallback): Callback that adds the entities.

    """
    async_add_entities([FreeMobileNotifyEntity(entry, entry.runtime_data)])


class FreeMobileNotifyEntity(NotifyEntity):
    """Send an SMS to the Free Mobile line of the config entry.

    Attributes:
        _attr_has_entity_name (bool): The entity takes the name of its device.
        _attr_name (None): None, so that the entity is the main feature of the device.
        _entry (FreeMobileConfigEntry): Config entry of the line.
        _client (FreeClient): Free Mobile SMS client of the line.
        _attr_unique_id (str): ID of the config entry.
        _attr_device_info (DeviceInfo): Service device of the line.

    """

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, entry: FreeMobileConfigEntry, client: FreeClient) -> None:
        """Initialize the notify entity.

        Args:
            entry (FreeMobileConfigEntry): Config entry of the line.
            client (FreeClient): Free Mobile SMS client of the line.

        """
        self._entry = entry
        self._client = client
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            entry_type=DeviceEntryType.SERVICE,
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="Free Mobile",
            name=entry.title,
        )

    @override
    async def async_send_message(self, message: str, title: str | None = None) -> None:
        """Send the message, and ask for a new API key when Free Mobile refuses the current one.

        Args:
            message (str): Text of the SMS.
            title (str | None): Ignored: an SMS has no title.

        """
        try:
            await super().async_send_message(message, title)
        except HomeAssistantError as err:
            if err.translation_key == ERRORS[HTTPStatus.FORBIDDEN]:
                self._entry.async_start_reauth(self.hass)
            raise

    @override
    def send_message(self, message: str, title: str | None = None) -> None:
        """Send the message as an SMS, without the emojis that Free Mobile refuses.

        Args:
            message (str): Text of the SMS.
            title (str | None): Ignored: an SMS has no title.

        Raises:
            HomeAssistantError: Only refused emojis, or the API cannot be reached or refuses the message.

        """
        message, removed = remove_refused_emojis(message)
        if removed:
            _LOGGER.warning(
                "Free Mobile does not accept these emojis, they were removed from the SMS: %s", " ".join(removed)
            )
            if not message.strip():
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="only_refused_emojis")

        try:
            response: FreeResponse = self._client.send_sms(message, timeout=10)  # pyright: ignore[reportUnknownMemberType]
        except RequestException as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="cannot_connect") from err

        if response.success():
            return

        status = cast("int", response.status_code)
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key=ERRORS.get(status, "unexpected_status"),
            translation_placeholders={"status": str(status)},
        )
