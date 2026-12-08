"""Config flow for the Free Mobile integration."""

from typing import Any, override

import probatio

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_NAME, CONF_USERNAME
from homeassistant.helpers.selector import (
    TextSelector,  # pyright: ignore[reportUnknownVariableType]
    TextSelectorConfig,
    TextSelectorType,
)

from .const import DOMAIN

STEP_USER_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Optional(CONF_NAME): TextSelector(),
        probatio.Required(CONF_USERNAME): TextSelector(
            TextSelectorConfig(type=TextSelectorType.TEXT, autocomplete="username")
        ),
        probatio.Required(probatio.Secret(CONF_ACCESS_TOKEN)): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password")
        ),
    }
)


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """Strip the surrounding whitespace that a copy and paste often brings.

    Args:
        user_input (dict[str, Any]): Values entered in the form.

    Returns:
        dict[str, Any]: The same values, stripped.

    """
    return {key: value.strip() for key, value in user_input.items()}


class FreeMobileConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Free Mobile: one entry per phone line.

    Attributes:
        VERSION (int): Version of the config entry data.

    """

    VERSION = 1

    @override
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Add a Free Mobile line.

        Args:
            user_input (dict[str, Any] | None): Values entered in the form, None before it is shown.

        Returns:
            ConfigFlowResult: The form, the created entry, or an abort when the line already exists.

        """
        if user_input is not None:
            user_input = _clean(user_input)
            await self.async_set_unique_id(user_input[CONF_USERNAME])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input.get(CONF_NAME) or user_input[CONF_USERNAME],
                data={
                    CONF_USERNAME: user_input[CONF_USERNAME],
                    CONF_ACCESS_TOKEN: user_input[CONF_ACCESS_TOKEN],
                },
            )

        return self.async_show_form(step_id="user", data_schema=STEP_USER_DATA_SCHEMA)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the name or the access token of a configured line.

        Args:
            user_input (dict[str, Any] | None): Values entered in the form, None before it is shown.

        Returns:
            ConfigFlowResult: The form, or an abort once the entry is updated or when the login changed.

        """
        entry = self._get_reconfigure_entry()

        if user_input is not None:
            user_input = _clean(user_input)
            await self.async_set_unique_id(user_input[CONF_USERNAME])
            self._abort_if_unique_id_mismatch()
            return self.async_update_reload_and_abort(
                entry,
                title=user_input.get(CONF_NAME) or user_input[CONF_USERNAME],
                data_updates={CONF_ACCESS_TOKEN: user_input[CONF_ACCESS_TOKEN]},
            )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA,
                {CONF_NAME: entry.title, CONF_USERNAME: entry.data[CONF_USERNAME]},
            ),
        )
