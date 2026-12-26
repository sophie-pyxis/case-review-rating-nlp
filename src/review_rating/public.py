"""Read the sample of real reviews that travels with this repository.

What it does: turns data/public/reviews.csv into the same records as the synthetic data.
Who calls it: study.py and language_model.py.
What it returns: a list of `Review`; a missing file raises `ReviewError` with an explanation.

    data/public/reviews.csv -> csv rows -> [Review(product, text, stars, recommends)]

The data has its own licence (CC BY-NC-SA 4.0, see data/public/README.md); the code is MIT.
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# csv handles commas and quotes inside the texts.
import csv

# Paths work the same on all systems.
from pathlib import Path

# The record that every module shares.
from review_rating.records import Review, ReviewError

# The data stays outside the package, because its licence differs from the code.
SAMPLE = Path(__file__).resolve().parents[2] / "data" / "public" / "reviews.csv"


# The path is a parameter only so that tests can use a small file.
def read_reviews(path: Path = SAMPLE) -> list[Review]:
    """Return the real reviews."""
    # Somebody may have removed the data because of its licence.
    if not path.is_file():
        # Say what is missing and where to read about it.
        raise ReviewError(f"{path} is missing; data/public/README.md explains where it comes from")
    # newline="" is what the csv module asks for.
    with path.open(encoding="utf-8", newline="") as file:
        # A dictionary per row keeps the code independent of the column order.
        rows = list(csv.DictReader(file))
    # The same record type means that every experiment works on both kinds of data.
    return [Review(int(row["product"]), row["text"], int(row["stars"]), row["recommends"] == "yes") for row in rows]
