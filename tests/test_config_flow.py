"""Tests for the Free Mobile config flow."""

from unittest.mock import AsyncMock

import pytest
from pytest_homeassistant.common import MockConfigEntry

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_NAME, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from .conftest import ACCESS_TOKEN, DOMAIN, USERNAME


@pytest.mark.parametrize(
    ("name", "expected_title"),
    [("Bastien", "Bastien"), ("", USERNAME), (None, USERNAME)],
)
async def test_user_flow(
    hass: HomeAssistant,
    mock_setup_entry: AsyncMock,
    name: str | None,
    expected_title: str,
) -> None:
    """A line is added with its name, or its login when no name is given."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    user_input = {CONF_USERNAME: f" {USERNAME} ", CONF_ACCESS_TOKEN: f"{ACCESS_TOKEN}\n"}
    if name is not None:
        user_input[CONF_NAME] = name
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == expected_title
    assert result["data"] == {CONF_USERNAME: USERNAME, CONF_ACCESS_TOKEN: ACCESS_TOKEN}
    assert result["result"].unique_id == USERNAME
    mock_setup_entry.assert_called_once()


async def test_user_flow_already_configured(hass: HomeAssistant, mock_config_entry: MockConfigEntry) -> None:
    """The same line cannot be added twice."""
    mock_config_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_USERNAME: USERNAME, CONF_ACCESS_TOKEN: "other"}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.parametrize(
    ("username", "reason", "expected_token"),
    [(USERNAME, "reconfigure_successful", "new-token"), ("87654321", "unique_id_mismatch", ACCESS_TOKEN)],
)
async def test_reconfigure_flow(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_setup_entry: AsyncMock,
    username: str,
    reason: str,
    expected_token: str,
) -> None:
    """Reconfigure changes the name and the token of a line, and refuses another login."""
    mock_config_entry.add_to_hass(hass)

    result = await mock_config_entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_NAME: "Phone", CONF_USERNAME: username, CONF_ACCESS_TOKEN: "new-token"},
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert mock_config_entry.data == {CONF_USERNAME: USERNAME, CONF_ACCESS_TOKEN: expected_token}


async def test_reauth_flow(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_setup_entry: AsyncMock,
) -> None:
    """Reauthentication replaces the API key of the line."""
    mock_config_entry.add_to_hass(hass)

    result = await mock_config_entry.start_reauth_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_ACCESS_TOKEN: " new-token "})

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert mock_config_entry.data == {CONF_USERNAME: USERNAME, CONF_ACCESS_TOKEN: "new-token"}
