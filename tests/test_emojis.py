"""Tests for the removal of the emojis that Free Mobile refuses."""

from custom_components.free_mobile_sms.emojis import remove_refused_emojis
import pytest


@pytest.mark.parametrize(
    ("message", "expected", "removed"),
    [
        ("Porte ouverte à 22 h, température : 19,5 °C", "Porte ouverte à 22 h, température : 19,5 °C", []),
        ("Alarme ✅ ❌ ⚠️ ☀️ ❤️ ✨ ©️ ™️ #️⃣ 1️⃣", "Alarme ✅ ❌ ⚠️ ☀️ ❤️ ✨ ©️ ™️ #️⃣ 1️⃣", []),
        ("Alarme 🚨 déclenchée", "Alarme  déclenchée", ["🚨"]),
        ("Réveil ⏰️ et ⭐", "Réveil  et ", ["⏰️", "⭐"]),
        ("Famille 👨‍👩‍👧 OK", "Famille  OK", ["👨", "👩", "👧"]),
        ("Pouce 👍🏽", "Pouce ", ["👍", "🏽"]),
        ("France 🇫🇷", "France ", ["🇫", "🇷"]),
        ("Cœur ❤️‍🔥", "Cœur ❤️", ["🔥"]),
    ],
)
def test_remove_refused_emojis(message: str, expected: str, removed: list[str]) -> None:
    """Accepted text and emojis are kept; refused emojis go, with their selectors and joiners."""
    assert remove_refused_emojis(message) == (expected, removed)
