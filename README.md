# Free Mobile SMS

[![Maintainer: bastgau](https://img.shields.io/badge/maintainer-bastgau-orange?logo=github&logoColor=%23959da5&labelColor=%232d333a)](https://github.com/bastgau)
[![Made with Python](https://img.shields.io/badge/Made_with-Python-blue?style=flat&logo=python&logoColor=%23959da5&labelColor=%232d333a)](https://www.python.org/)
[![Made for Home Assistant](https://img.shields.io/badge/Made_for-Homeassistant-blue?style=flat&logo=homeassistant&logoColor=%23959da5&labelColor=%232d333a)](https://www.home-assistant.io/)
[![GitHub Release](https://img.shields.io/github/v/release/bastgau/ha-free-mobile?logo=github&logoColor=%23959da5&labelColor=%232d333a&color=%230e80c0)](https://github.com/bastgau/ha-free-mobile/releases)
[![HACS validation](https://github.com/bastgau/ha-free-mobile/actions/workflows/validate-for-hacs.yml/badge.svg)](https://github.com/bastgau/ha-free-mobile/actions/workflows/validate-for-hacs.yml)
[![HASSFEST validation](https://github.com/bastgau/ha-free-mobile/actions/workflows/validate-with-hassfest.yml/badge.svg)](https://github.com/bastgau/ha-free-mobile/actions/workflows/validate-with-hassfest.yml)

Free Mobile SMS notifications for Home Assistant

## Installation

### Installation via Home Assistant Marketplace

1. Add this repository as a custom repository to Marketplace (until it is listed in the Marketplace default store):

[![Add Repository](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bastgau&repository=ha-free-mobile&category=Integration)

2. Use Marketplace to install the integration.
3. Restart Home Assistant.
4. Set up the integration using the UI:

[![Add Integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=free_mobile_sms)

### Manual Installation

1. Download the integration files from the GitHub repository.
2. Place the `free_mobile_sms` folder in the `custom_components` directory of Home Assistant.
3. Restart Home Assistant.
4. Set up the integration using the UI:

[![Add Integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=free_mobile_sms)

## Configuration

This integration is an alternative to the Home Assistant core `free_mobile` integration, under its own domain `free_mobile_sms` so that both never conflict. It uses the same `freesms` library, but where the core integration only offers a legacy `notify` service configured in YAML, this one is set up from the UI and provides a `notify` entity for each line. It has no YAML configuration and does not import the core `notify` platform entries: remove them once the lines are set up here.

1. In your Free Mobile subscriber area, enable the **Notifications par SMS** option and copy the API key it gives.
2. In Home Assistant, **Settings > Devices & services > Add integration > Free Mobile SMS**, then enter:
   - **Name** (optional): name of the line in Home Assistant, the login by default.
   - **Login**: Free Mobile subscriber login of the line.
   - **API key**: the key from step 1.
3. Each line is a separate entry with its own `notify` entity. Send an SMS with the `notify.send_message` action:

   ```yaml
   action: notify.send_message
   target:
     entity_id: notify.my_line
   data:
     message: "Hello from Home Assistant"
   ```

To change the name or the API key of a line, use **Reconfigure** on its entry. The login cannot change: add the other line as a new entry instead.

When Free Mobile refuses the API key (HTTP 403), Home Assistant asks for a new one: open the **Reconfigure** notice of the entry in **Settings > Devices & services** and enter the key from the subscriber area.

Free Mobile only sends SMS to the line that owns the login, so there is no recipient to set. An SMS has no title: the entity does not offer the title feature.

Free Mobile only accepts some emojis: those of the Miscellaneous Symbols and Dingbats blocks (☀️ ✅ ❌ ⚠️ ❤️ ✨ ☎️ ✉️…), ©️ ®️ ™️ ℹ️ ‼️ ⁉️ and the keycaps (1️⃣ #️⃣). The other emojis (😀 🔥 🚨 ⭐ ⏰ flags…) are removed from the SMS before it is sent, with a warning in the log that names them; a message made only of such emojis is not sent.

## Development

The repository comes with a devcontainer: open it in VS Code and choose "Reopen in Container". Then:

```bash
scripts/lint     # ruff, pylint, pyright, docstring-linter, Prettier
scripts/test     # pytest with the coverage gate
scripts/develop  # Home Assistant on http://localhost:8123, configuration in ./config
```

The scripts are described in [scripts/README.md](scripts/README.md). The development environment is managed by [ha-dev-environment](https://github.com/bastgau/ha-dev-environment): `uvx --from copier copier update` brings in its changes.

## License

MIT, see [LICENSE](LICENSE).
