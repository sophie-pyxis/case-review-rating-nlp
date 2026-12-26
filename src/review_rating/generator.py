"""Write synthetic Brazilian Portuguese reviews that get harder one step at a time.

What it does: builds sentences from a small grammar, then adds one difficulty per level.
Who calls it: study.py for the experiments; the tests.
What it returns: a list of `Review`, always the same one for the same level, size and seed.

    product (quality, name) -> intent 1..5 -> opinions -> join with facts -> spelling -> text
                                   |                                                       |
                                   +-> two readers turn the intent into stars -------------+-> Review
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json reads the word lists.
import json

# Python's own generator is stable between versions for the calls used here.
import random

# A frozen record keeps the facts of a product together.
from dataclasses import dataclass

# Ordered names for the levels, so "at least level 3" can be written as a comparison.
from enum import IntEnum

# Finds the word list inside the installed package, even in a zip file.
from importlib import resources

# Any describes the nested word list, which has several shapes.
from typing import Any

# The record that every module shares.
from review_rating.records import STARS, Review

# New words belong to test products only, so the generator asks the split.
from review_rating.split import is_test_product

# The word list is data: a linguist can change it without reading Python.
WORDS: dict[str, Any] = json.loads(resources.files("review_rating").joinpath("lexicon.json").read_text("utf-8"))
# Share of each star, close to the public corpus in data/public: many fives, few twos.
SHARES = (0.21, 0.06, 0.12, 0.25, 0.36)
# How far a reader moves from the intent: an assumption of ours, not a measured fact.
READERS = {0: 0.70, 1: 0.13, -1: 0.13, 2: 0.02, -2: 0.02}
# Syllables for product names that exist nowhere.
SYLLABLES = ("ze", "lu", "mo", "ka", "vi", "ro", "ta", "ne", "fi", "do", "gu", "ba")


# Each level keeps the difficulties of the levels before it.
class Level(IntEnum):
    """Steps of realism, from easiest to hardest."""

    # The twenty sentences of the first version of this case.
    PHRASES = 0
    # Sentences built from parts, with product names and a long tail of products.
    GRAMMAR = 1
    # Good and bad opinions in the same review.
    MIXED = 2
    # "Não é ruim" (it is not bad) and other turned meanings.
    NEGATION = 3
    # Praise that means the opposite.
    IRONY = 4
    # Typing mistakes, short forms and regional expressions.
    SPELLING = 5
    # Two people give different stars to the same text.
    READERS = 6
    # The products of the test side bring words that the training never had.
    NEW_WORDS = 7


# Facts of a product that influence its reviews.
@dataclass(frozen=True)
class Product:
    """One product of the invented shop."""

    # The number used by the split.
    number: int
    # An invented name, unique per product.
    name: str
    # Above zero pulls the stars up; below zero pulls them down.
    quality: float


# The class carries the random generator and the level through the small steps.
class Writer:
    """Writes one review at a time."""

    # A private generator keeps the result independent from other code.
    def __init__(self, level: Level, seed: int) -> None:
        """Remember the level and start the random generator."""
        # Decides which difficulties are switched on.
        self.level = level
        # Seeded by a fixed text, so each level has its own but repeatable sequence.
        self.random = random.Random(f"{seed}-{int(level)}")

    # The new list is used only where the study wants surprise.
    def pick(self, kind: str, strength: int, new: bool) -> str:
        """Choose one entry of a word list by strength."""
        # Half of the entries of a new product are new words, the other half are known.
        source = "new" if new and self.random.random() < 0.5 else "known"
        # The same shape serves adjectives and clauses.
        options: list[str] = WORDS[kind][source][str(strength)]
        # Every entry has the same chance.
        return self.random.choice(options)

    # Portuguese adjectives agree with the noun.
    def adjective(self, strength: int, new: bool = False, feminine: bool = False) -> str:
        """Choose an adjective in the right gender."""
        # Entries look like "bom/boa": good, masculine and feminine.
        return self.pick("adjectives", strength, new).split("/")[1 if feminine else 0]

    # Slots keep the templates short and the number of sentences large.
    def fill(self, template: str) -> str:
        """Replace every slot of a template with a word."""
        # Opinion slots take adjectives of a fixed strength.
        slots = {"great": self.adjective(2), "good": self.adjective(1)}
        # The two bad ones follow the same rule.
        slots |= {"bad": self.adjective(-1), "awful": self.adjective(-2)}
        # Facts take a person, a moment or a state.
        slots |= {name: self.random.choice(options) for name, options in WORDS["slots"].items()}
        # Slots that the template does not use are ignored by format.
        return template.format(**slots)

    # One opinion is one clause about the product or about a part of it.
    def opinion(self, strength: int, new: bool, traits: set[str]) -> str:
        """Write one clause with a strength from -2 to 2."""
        # The draw decides which kind of clause comes out.
        draw = self.random.random()
        # Irony appears only in very bad reviews, as praise with a bad ending.
        if self.level >= Level.IRONY and strength == -2 and draw < 0.2:
            # The mark lets the study measure this group alone.
            traits.add("irony")
            # The words are positive and the meaning is not.
            return self.fill(self.random.choice(WORDS["irony"]))
        # Regional expressions are rare in the training, as in a national shop.
        if self.level >= Level.SPELLING and draw > 0.93:
            # The mark lets the study measure this group alone.
            traits.add("regional")
            # These words exist in one region and may be unknown elsewhere.
            return str(self.random.choice(WORDS["regional"][str(strength)]))
        # At least one clause in four turns its meaning with a "não" (not).
        if self.level >= Level.NEGATION and draw < 0.45:
            # The mark lets the study measure this group alone.
            traits.add("negation")
            # The strength is that of the whole clause, after the turn.
            return self.fill(self.random.choice(WORDS["negated"][str(strength)]))
        # Many of the rest are general clauses.
        if draw < 0.7:
            # For example "superou as expectativas" (better than expected).
            return self.pick("clauses", strength, new)
        # The others judge one part of the product.
        aspect = self.random.choice(WORDS["aspects"]["new" if new and self.random.random() < 0.5 else "known"])
        # "a" opens a feminine noun, "o" a masculine one.
        return f"{aspect} é {self.adjective(strength, new, feminine=aspect.startswith('a '))}"

    # People mix good and bad points, and the stars follow the balance.
    def strengths(self, intent: int, traits: set[str]) -> list[int]:
        """Choose the strength of each opinion for a given intent."""
        # Three stars mean strength zero.
        centre = intent - 3
        # Most reviews are short.
        count = self.random.choice((1, 1, 2, 2, 3))
        # Without mixing, every opinion says the same.
        if self.level < Level.MIXED or self.random.random() < 0.55:
            # A clear review.
            return [centre] * count
        # The mark lets the study measure this group alone.
        traits.add("mixed")
        # One opinion goes against the others; a neutral review gets one of each side.
        against = -1 if centre > 0 else 1
        # Three stars often mean "great, but".
        return [*[centre] * count, against] if centre else [2, -2]

    # Facts carry no opinion, but they fill real reviews.
    def fact(self, product: Product) -> str:
        """Write one clause without an opinion."""
        # Some customers name the product, which is how a model can learn products.
        if self.random.random() < 0.35:
            # The name appears as people write it.
            return f"comprei o {product.name}"
        # The others tell when, for whom or how.
        return self.fill(self.random.choice(WORDS["facts"]))

    # The order of the parts varies, as in real texts.
    def compose(self, product: Product, intent: int, traits: set[str]) -> str:
        """Write the full text of one review."""
        # New words need the last level and a product of the test side.
        new = self.level >= Level.NEW_WORDS and is_test_product(product.number)
        # The strengths come first, because the links depend on them.
        strengths = self.strengths(intent, traits)
        # The text starts with the first opinion.
        text = self.opinion(strengths[0], new, traits)
        # Then each opinion is linked to the one before.
        for before, strength in zip(strengths, strengths[1:], strict=False):
            # A change of side needs a "but".
            turn = "turn" if before * strength < 0 else "same"
            # Add the link and the clause.
            text += self.random.choice(WORDS["links"][turn]) + self.opinion(strength, new, traits)
        # Two reviews in three also tell a fact.
        if self.random.random() < 0.67:
            # The fact goes to the front or to the end.
            parts = [text, self.fact(product)]
            # Shuffle in place.
            self.random.shuffle(parts)
            # A comma joins them, as on a phone.
            text = ", ".join(parts)
        # The spelling comes last, because it changes the finished text.
        return self.misspell(text, traits) if self.level >= Level.SPELLING else text

    # Real writers type fast on a small keyboard.
    def misspell(self, text: str, traits: set[str]) -> str:
        """Add short forms and typing mistakes to a third of the texts."""
        # About two thirds write in the standard way.
        if self.random.random() > 0.35:
            # Leave the text as it is.
            return text
        # The mark lets the study measure this group alone.
        traits.add("internet")
        # Short forms such as "vc" replace whole words.
        words = [WORDS["short_forms"].get(word, word) for word in text.split(" ")]
        # One word in eight gets a typing mistake.
        return " ".join(self.slip(word) if self.random.random() < 0.12 else word for word in words)

    # The three slips cover common typing mistakes: missing, swapped and repeated letters.
    def slip(self, word: str) -> str:
        """Make one typing mistake in a word."""
        # Short words would become unreadable.
        if len(word) < 4:
            # Leave them alone.
            return word
        # The first letter is usually right.
        at = self.random.randrange(1, len(word) - 1)
        # The first version loses one letter.
        lost = word[:at] + word[at + 1 :]
        # The second version swaps two neighbours.
        swapped = word[:at] + word[at + 1] + word[at] + word[at + 2 :]
        # The third version repeats a letter for emphasis; all three have the same chance.
        return self.random.choice((lost, swapped, word[:at] + word[at] * 3 + word[at + 1 :]))

    # Two people with the same evidence can give different stars.
    def read(self, intent: int) -> int:
        """Turn an intent into the stars of one reader."""
        # Before this level both readers agree with the writer.
        if self.level < Level.READERS:
            # No noise is added.
            return intent
        # The distance comes from the assumption at the top of the file.
        moved = intent + self.random.choices(list(READERS), list(READERS.values()))[0]
        # The scale has ends.
        return min(max(moved, STARS[0]), STARS[-1])

    # One call gives one complete record.
    def review(self, product: Product) -> Review:
        """Write one review of a product."""
        # A good product gets more fives and fewer ones.
        weights = [share * 2.0 ** (product.quality * (star - 3)) for star, share in zip(STARS, SHARES, strict=True)]
        # What the writer means.
        intent = self.random.choices(STARS, weights)[0]
        # Difficulties are collected while the text is written.
        traits: set[str] = set()
        # The first level uses the fixed sentences of the first version.
        text = self.phrase(intent) if self.level == Level.PHRASES else self.compose(product, intent, traits)
        # The first reader is the customer.
        given = self.read(intent)
        # The answer to "do you recommend it" follows the stars, as in the public corpus.
        recommends = self.random.random() < (0.03, 0.25, 0.89, 0.98, 0.99)[given - 1]
        # The second reader sees the same text and decides alone.
        return Review(product.number, text, given, recommends, self.read(intent), intent, frozenset(traits))

    # Kept so that the ladder starts where the first version of this case stood.
    def phrase(self, intent: int) -> str:
        """Join one fixed sentence and one fixed fact."""
        # Twenty sentences times four facts times two orders give only 160 texts.
        parts = [self.random.choice(WORDS["phrases"][str(intent)]), self.random.choice(WORDS["phrase_facts"])]
        # The order varies.
        self.random.shuffle(parts)
        # One comma, as in the first version.
        return ", ".join(parts)


# A few products sell a lot and most sell once or twice.
def catalogue(products: int, seed: int) -> tuple[list[Product], list[float]]:
    """Invent products, and how often each one is reviewed."""
    # Separate from the writer, so every level describes the same shop.
    draw = random.Random(f"shop-{seed}")
    # Names are unique, or two products would share their reputation; a dictionary keeps the order.
    names: dict[str, None] = {}
    # Draw until there are enough.
    while len(names) < products:
        # Four syllables give twenty thousand names; a repeated one changes nothing.
        names["".join(draw.choices(SYLLABLES, k=4))] = None
    # The quality has a normal spread around zero.
    made = [Product(number, name, draw.gauss(0, 0.7)) for number, name in enumerate(names)]
    # Popularity falls with the rank, which gives the long tail.
    return made, [1 / (rank + 3) for rank in range(products)]


# The only function that other modules need.
def write_reviews(level: Level, rows: int = 6000, products: int = 1500, seed: int = 3) -> list[Review]:
    """Write a set of reviews at one level of realism."""
    # One writer per set keeps the levels independent.
    writer = Writer(level, seed)
    # The invented shop.
    made, popularity = catalogue(products, seed)
    # Choose a product for each row, then write about it.
    return [writer.review(product) for product in writer.random.choices(made, popularity, k=rows)]
