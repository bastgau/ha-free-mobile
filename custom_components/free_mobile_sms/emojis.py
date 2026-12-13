"""Removal of the emojis that the Free Mobile SMS API refuses.

Free Mobile publishes no documentation of the characters its SMS API accepts. The emojis kept here
are the 134 that the `freemobile-api` project (github.com/Zarcross-dev/freemobile-api, emojis.js)
lists as tested and confirmed to work: those of the Miscellaneous Symbols and Dingbats blocks
(☀️, ✅, ❌, ⚠️, ❤️…), ©️, ®️, ™️, the information source, ‼️, ⁉️ and the keycaps. Every other emoji is removed: all
those outside the Basic Multilingual Plane (😀, 🔥, 🚨, flags…), none of which is in that list,
and the Basic Multilingual Plane emojis listed below.
"""

import re

# Characters outside the Basic Multilingual Plane: every emoji there (faces, flags, skin tones,
# tags) is refused, and no character of an accepted emoji lies there.
_OUTSIDE_BMP = "\U00010000-\U0010ffff"

# Emojis of the Basic Multilingual Plane that are not in the list of accepted emojis.
_REFUSED_BMP = (
    "↔-↙↩↪"  # ↔ ↕ ↖ ↗ ↘ ↙ ↩ ↪
    "⌚⌛⌨⏏⏩-⏳⏸-⏺"  # ⌚ ⌛ ⌨ ⏏ ⏩…⏳ ⏸ ⏹ ⏺
    "Ⓜ▪▫▶◀◻-◾"  # Ⓜ ▪ ▫ ▶ ◀ ◻ ◼ ◽ ◾
    "⤴⤵⬅-⬇⬛⬜⭐⭕"  # ⤴ ⤵ ⬅ ⬆ ⬇ ⬛ ⬜ ⭐ ⭕
    "〰〽㊗㊙"  # 〰 〽 ㊗ ㊙
)

# A refused character with what belongs to it: the variation selector or keycap mark that follows
# it, and the zero width joiners that tie it to the rest of an emoji sequence.
_REFUSED = re.compile(f"‍?[{_OUTSIDE_BMP}{_REFUSED_BMP}][️⃣]?‍?")


def remove_refused_emojis(message: str) -> tuple[str, list[str]]:
    """Remove from a message the emojis that the Free Mobile SMS API refuses.

    Args:
        message (str): Text of the SMS.

    Returns:
        tuple[str, list[str]]: The message without the refused emojis, and the emojis removed in order.

    """
    removed: list[str] = []

    def _remove(match: re.Match[str]) -> str:
        removed.append(match.group().strip("‍"))
        return ""

    return _REFUSED.sub(_remove, message), removed
