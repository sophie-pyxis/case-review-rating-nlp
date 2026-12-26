"""Prove that the documentation says what the code does, in both languages.

What it does: draws again, compares with the committed files, and runs the simulator beside Python.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion means that `tasks.py demo` or `tasks.py docs` was forgotten.

    build_docs == docs/**/*.svg, docs/index.html, docs/pt/index.html
    results.json, measured.json == README tables        simulator.js == models.py
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json carries the cases to Node and back.
import json

# re finds tables, links and addresses.
import re

# which() tells whether Node is installed.
import shutil

# Node runs as a separate program.
import subprocess

# sys.path needs the tools folder, which is not an installed package.
import sys

# Paths work the same on all systems.
from pathlib import Path

# pytest repeats tests and skips one without Node.
import pytest

# The Python side of the simulator.
from review_rating.metrics import answers
from review_rating.models import WordModel  # the same class that the study trains

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# The tools are scripts, so their folder is added by hand.
sys.path.insert(0, str(ROOT / "tools"))

# The language of figures and page.
# The builder of figures and page, importable after the line above.
import build_docs
import words  # the module that knows the language of the page

# Both versions of the main document.
READMES = {"en-GB": ROOT / "README.md", "pt-BR": ROOT / "README.pt-BR.md"}
# Texts with traps: accents, signs, repetition, names of object fields, unknown words and nothing.
CASES = [
    # Praise in a normal text, "I loved it, highly recommended".
    "amei demais, recomendo muito",
    # Capitals, accents and signs, "It did NOT meet expectations!".
    "NÃO superou as expectativas!!",
    # The same word many times.
    "bom bom bom, muito bom",
    # Names that every JavaScript object has.
    "constructor toString __proto__ bom",
    # A name that only the leaked model knows.
    "comprei o guronero",
    # No known word.
    "lorem ipsum",
    # No word at all.
    "",
]


# A figure from last month may show a rule that no longer exists.
@pytest.mark.parametrize("code", words.LANGUAGES)
def test_figures_and_page_are_up_to_date(code: str) -> None:
    """Drawing again gives the committed files, and every text has a translation."""
    # The committed files, read before the build writes the figures again.
    found = [*(ROOT / "docs").rglob("*.svg"), *(ROOT / "docs").rglob("*.html")]
    # Compared as text, so line ends do not matter.
    before = {file: file.read_text(encoding="utf-8") for file in found}
    # Everything inside the block uses this language.
    with words.language(code):
        # Every figure and the page.
        for file, text in build_docs.build().items():
            # The name helps to find the stale one.
            assert before[file] == text, f"{file.name} is stale: run python tasks.py docs"
    # A half-translated page would confuse more than an English one.
    assert words.missing == []


# The README is read more often than the results files.
@pytest.mark.parametrize("code", words.LANGUAGES)
def test_the_readme_shows_the_measured_numbers(code: str) -> None:
    """Every table row of the page with numbers is in the README, in the same language."""
    # Table rows of the document, without the spaces around the cells.
    lines = READMES[code].read_text(encoding="utf-8").splitlines()
    # One list of cells per row.
    shown = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines if line.startswith("|")]
    # Numbers and names change with the language.
    with words.language(code):
        # The four tables of the page.
        tables = (build_docs.result_rows(), build_docs.leak_rows(), build_docs.doubt_rows(), build_docs.cost_rows())
        # Each cell as the page shows it.
        expected = [[words.say(cell) for cell in row] for table in tables for row in table]
    # The difference names the wrong rows.
    assert [row for row in expected if row not in shown] == []


# A page that needs another server stops working when that server does.
def test_the_page_loads_nothing_from_outside() -> None:
    """Links may leave the page; scripts, styles, pictures and fonts may not."""
    # Both pages and all figures.
    files = [ROOT / "docs" / "index.html", ROOT / "docs" / "pt" / "index.html", *(ROOT / "docs" / "img").rglob("*.svg")]
    # Ways in which a browser loads something.
    loading = re.compile(r"""(?:\ssrc=["']|<link[^>]*href=["']|url\(|@import\s+["'])https?:""")
    # An empty list means that everything is inside.
    assert [file.name for file in files if loading.search(file.read_text(encoding="utf-8"))] == []


# A broken link in a study guide ends the study.
def test_links_between_documents_work() -> None:
    """Every relative link leads to a file."""
    # README, guides and decision records of both languages, and the note about the data.
    documents = [*READMES.values(), *(ROOT / "docs").rglob("*.md"), ROOT / "data" / "public" / "README.md"]
    # One document after the other.
    for document in documents:
        # The part in round brackets, without an anchor.
        for target in re.findall(r"\]\(([^)#\s]+)\)", document.read_text(encoding="utf-8")):
            # Tests run without a network, so web addresses are not opened.
            if not target.startswith("http"):
                # The link starts at the folder of the document.
                assert (document.parent / target).exists(), f"{document.name}: {target}"


# Two languages drift apart when only one of them is edited.
def test_every_document_exists_in_both_languages() -> None:
    """The Portuguese folder has the same files, and each document links to the other version."""
    # English is the default, so its files are directly in docs/.
    folder = ROOT / "docs"
    # Guides first, decision records second.
    files = [*folder.glob("*.md"), *(folder / "adr").glob("*.md")]
    # Names relative to the folder can be compared between languages.
    english = {file.relative_to(folder) for file in files}
    # The Portuguese versions.
    translated = [*(folder / "pt-BR").rglob("*.md")]
    # The same names on both sides.
    assert english == {file.relative_to(folder / "pt-BR") for file in translated}
    # The switch is the first line of every document.
    for file in [*READMES.values(), *files, *translated]:
        # Only the first line counts, because a reader sees it first.
        first = file.read_text(encoding="utf-8").splitlines()[0]
        # The language of the file is bold, the other one is a link.
        assert first.startswith("**English** | [") or first.endswith("| **Português**"), file.name


# The simulator repeats the arithmetic in another language, so it needs a proof.
@pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed; it is needed only for this test")
@pytest.mark.parametrize("name", ["honest", "leaked"])
def test_the_simulator_rates_like_python(name: str) -> None:
    """Browser and Python give the same stars, chances, doubt and decision."""
    # The file that travels inside the page.
    exported = json.loads((ROOT / "docs" / "site" / "models.json").read_text(encoding="utf-8"))
    # The real script of the page, not a copy.
    source = (ROOT / "docs" / "site" / "simulator.js").read_text(encoding="utf-8")
    # Model, texts and limit as JavaScript values.
    data = f"const model = {json.dumps(exported[name])}, cases = {json.dumps(CASES)}, limit = {exported['limit']};"
    # One object per text, with the decision of the rule.
    rate = "(text) => { const r = Reader.rate(model, text); return { ...r, ok: Reader.answers(r, limit) }; }"
    # Printed as one JSON line for Python.
    call = f"console.log(JSON.stringify(cases.map({rate})));"
    # The whole script goes in through the standard input, so no quoting is needed.
    script = f"{source}\n{data}\n{call}"
    # An error inside Node fails the test through check=True.
    ran = subprocess.run(["node", "-"], input=script, capture_output=True, encoding="utf-8", check=True)
    # The Python model with the same rounded numbers.
    model = WordModel.load(json.dumps(exported[name]))
    # Compare text by text.
    for text, here, there in zip(CASES, model.rate(CASES), json.loads(ran.stdout), strict=True):
        # The same answer and the same decision.
        assert (here.stars, answers(here, exported["limit"])) == (there["stars"], there["ok"]), text
        # The same chances up to rounding.
        assert there["chances"] == pytest.approx(here.chances), text
        # The same doubt and the same share of known words.
        assert (there["doubt"], there["known"]) == pytest.approx((here.expected_error, here.known)), text
