"""Cut a text into the pieces that the model knows.

What it does: removes accents and capitals, finds words, and joins neighbours in pairs.
Who calls it: models.py for training; split.py to find copies; docs/site/simulator.js repeats the same rules.
What it returns: a list of words and pairs in reading order.

    I did not like it:
    "Não gostei!" -> plain() -> "nao gostei" -> terms() -> ["nao", "gostei", "nao gostei"]
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# itertools walks over neighbours.
import itertools

# re finds the words.
import re

# unicodedata separates a letter from its accent.
import unicodedata

# Letters and digits only; punctuation is lost, which is one reason why irony is missed.
WORD = re.compile(r"[a-z0-9]+")


# Writers on a phone often drop accents, so both spellings must meet.
def plain(text: str) -> str:
    """Return the text in lower case, without accents and punctuation."""
    # NFD writes "ã" as "a" plus a separate mark.
    split = unicodedata.normalize("NFD", text.lower())
    # The marks are removed first, or the word pattern would cut the word at each accent.
    letters = "".join(sign for sign in split if not unicodedata.combining(sign))
    # One space between words makes copies identical.
    return " ".join(WORD.findall(letters))


# Only pairs tell "não gostei" (I did not like it) from "gostei" (I liked it) with a "não" elsewhere.
def terms(text: str) -> list[str]:
    """Return single words, then pairs of neighbours."""
    # The cleaned words, in order.
    words = plain(text).split()
    # A pair keeps a space, so it can never be confused with a word.
    return words + [f"{first} {second}" for first, second in itertools.pairwise(words)]
