"""Make data/public/reviews.csv from the official file of the B2W-Reviews01 corpus.

What it does: checks the file, removes personal data, draws whole products and writes a small sample.
Who calls it: nobody in the normal path; a person who wants to repeat or audit the sample.
What it returns: data/public/reviews.csv with four columns: product, stars, recommends, text.

    official CSV -> sha256 check -> drop personal data -> draw products -> new numbers -> reviews.csv

Run: python -I tools/sample_public_data.py path/to/B2W-Reviews01.csv
"""

# csv reads quoted texts with commas and line breaks.
import csv

# hashlib proves that the input is the published file.
import hashlib

# random draws the products with a fixed seed.
import random

# re finds personal data.
import re

# sys gives the path and the exit code.
import sys

# Groups need a dictionary that creates its lists.
from collections import defaultdict

# Paths work the same on all systems.
from pathlib import Path

# The file at commit 4639429 of github.com/americanas-tech/b2w-reviews01.
SHA256 = "821fb0bf9f7230b0fba4e4f9fadd75a66d1a9ff0b1657810791d33007eb2ab38"
# The sample is small enough for Git and large enough for the intervals.
ROWS = 4000
# One famous product must not fill the sample.
MOST = 30
# Contacts, long numbers and words that announce a name or a document.
CONTACT = r"@|www|http|\d{5,}|\d{4}-\d{4}|\bcpf\b|\brg\b|whats|protocolo|\bnota fiscal n"
# People who introduce themselves or name an employee.
NAMED = r"meu nome|me chamo|\bsou o\b|\bsou a\b|\bsra?\b\.?|\bvendedor[ae]?\b|\batendente\b|\bgerente\b|\bdona?\b"
# Endearments and titles that are usually followed by a name.
FAMILY = r"\b(?:filh|net|sobrinh|espos|amig|irm)\w+ [A-Z][a-z]+|\bass(?:inado)?:"
# Everything together; the family pattern needs capitals, so it stays apart.
PERSONAL = re.compile(f"{CONTACT}|{NAMED}", re.IGNORECASE)
# Written to the repository folder, wherever the script is started.
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "public" / "reviews.csv"


# Doubt is enough to drop a text: there are many more than we need.
def is_safe(text: str) -> bool:
    """Say whether a text has no sign of personal data and a normal length."""
    # Very long texts tell personal stories more often.
    return 0 < len(text) <= 600 and not PERSONAL.search(text) and not re.search(FAMILY, text)


# One pass over the official file.
def main(source: Path) -> int:
    """Write the sample and return the exit code."""
    # A different file would give a different sample with the same name.
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256:
        # Stop before anything is written.
        print("This is not the published file: the checksum differs.")
        # One tells the shell that it failed.
        return 1
    # Rows by product; the reviewer fields are never copied.
    groups: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    # newline="" lets the csv module handle line breaks inside texts.
    with source.open(encoding="utf-8", newline="") as file:
        # Each row is a dictionary by column name.
        for row in csv.DictReader(file):
            # Line breaks and double spaces would make the file hard to compare.
            text = " ".join(row["review_text"].split())
            # A few rows have no answer to one of the two questions.
            if is_safe(text) and row["overall_rating"] in "12345" and row["recommend_to_a_friend"] in ("Yes", "No"):
                # Keep only what the study needs.
                groups[row["product_id"]].append((row["overall_rating"], row["recommend_to_a_friend"].lower(), text))
    # Sorted first, so the draw does not depend on the order of the file.
    products = sorted(groups)
    # A fixed seed makes the sample repeatable.
    draw = random.Random(20261225)
    # Random order also hides the original product number.
    draw.shuffle(products)
    # The rows of the sample.
    rows: list[tuple[int, str, str, str]] = []
    # New numbers start at one.
    for number, product in enumerate(products, start=1):
        # Enough rows end the draw.
        if len(rows) >= ROWS:
            # Leave the loop with whole products only.
            break
        # At most thirty reviews of each product.
        rows.extend((number, *review) for review in groups[product][:MOST])
    # Create the folder on the first run.
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    # Unix line ends keep the file equal on all systems.
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        # The writer quotes the texts that need it.
        writer = csv.writer(file, lineterminator="\n")
        # The header names the four columns.
        writer.writerow(("product", "stars", "recommends", "text"))
        # All rows at once.
        writer.writerows(rows)
    # Say what was written.
    print(f"{len(rows)} reviews of {rows[-1][0]} products -> {OUTPUT}")
    # Zero tells the shell that it worked.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # The only argument is the path of the official file.
    sys.exit(main(Path(sys.argv[1])))
