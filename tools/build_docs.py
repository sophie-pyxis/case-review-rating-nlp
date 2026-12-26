"""Draw every figure and write the interactive page, in English and in Portuguese.

What it does: turns docs/results.json and docs/measured.json into pictures and pages.
Who calls it: `python tasks.py docs`; tests/test_docs.py calls `build` to see that nothing is stale.
What it returns: `build` returns a dictionary from path to text; `main` writes it for both languages.

    results.json, measured.json -> drawings --+-> say() -> en-GB: docs/index.html,    docs/img/
    docs/site/ (page parts, two models) ------+         -> pt-BR: docs/pt/index.html, docs/img/pt/
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# json reads the results.
import json

# Paths work the same on all systems.
from pathlib import Path

# Any describes the nested results.
from typing import Any

# The language of figures and page.
import words

# The engine that refuses unreadable figures.
from figures import INK_SOFT, KINDS, Figure, sequence

# The template of the page.
from page import Page, render

# The opening scene has its own file, because it is only drawing.
from scene import market

# The repository is the folder above tools/.
ROOT = Path(__file__).resolve().parents[1]
# All documents live here.
DOCS = ROOT / "docs"
# Numbers that are equal on every machine.
RESULTS: dict[str, Any] = json.loads((DOCS / "results.json").read_text(encoding="utf-8"))
# Numbers of one machine, with its date.
MEASURED: dict[str, Any] = json.loads((DOCS / "measured.json").read_text(encoding="utf-8"))
# Short names for the parts that many drawings use.
TRANSFER, LARGE = RESULTS["transfer"], MEASURED["models"]["language_model"]
# The address of the repository.
REPOSITORY = "https://github.com/sophie-pyxis/case-review-rating-nlp"
# The date of the measurement, as a person writes it.
MEASURED_ON = "26 December 2026"
# Readable names of the eight levels.
LEVELS = {
    # The data of the first version.
    "phrases": "20 fixed sentences",
    # Built by rules.
    "grammar": "+ grammar",
    # Good and bad together.
    "mixed": "+ mixed opinions",
    # Meanings turned by a word.
    "negation": "+ negation",
    # Praise that is not praise.
    "irony": "+ irony",
    # Typing on a phone.
    "spelling": "+ typing mistakes",
    # Two people, one text.
    "readers": "+ readers disagree",
    # Vocabulary of new products.
    "new_words": "+ new words",
}


# The first picture of the problem: easy data makes a great score.
def ladder() -> Figure:
    """Draw agreement per level for the model and for a second person."""
    # The eight steps.
    steps = RESULTS["ladder"]
    # The two ends for the title.
    first, last = steps[0]["words"]["kappa"], steps[-1]["words"]["kappa"]
    # The title carries both numbers.
    title = f"The same model falls from {first:.2f} to {last:.2f} when the synthetic text gets realistic"
    # What a longer bar means.
    how = "Each row adds one difficulty to the row above. A longer bar means more agreement with the stars (kappa)."
    # Tall enough for eight pairs of bars.
    figure = Figure("ladder", title, "Chart of results", how, "Bars of kappa for eight levels of realism", 436)
    # Colour key on top.
    figure.text(20, 14, "Violet: word model", 13.5, KINDS["app"], bold=True)
    # The colour of people is pink in every figure.
    figure.text(260, 14, "Pink: a second person reads the same text", 13.5, KINDS["person"], bold=True)
    # Rows start under the key.
    y = 32.0
    # One pair of bars per level.
    for step in steps:
        # Name of the level.
        figure.text(20, y + 24, LEVELS[step["level"]], 13.5)
        # Model above, person below.
        for name, kind, shift in (("words", "app", 0), ("second_reader", "person", 20)):
            # Agreement of this reader.
            value = step[name]["kappa"]
            # The scale starts at zero, so lengths are honest.
            shape = f'x="205" y="{y + shift:g}" width="{460 * value:g}" height="17" rx="4"'
            # The bar breathes softly but keeps its length.
            figure.raw(f'<rect class="breathe" {shape} fill="{KINDS[kind]}" fill-opacity=".85"/>')
            # The number stands at the end of the bar.
            figure.text(213 + 460 * value, y + shift + 13.5, f"{value:.3f}", 13, bold=True)
        # Go down to the next level.
        y += 50
    # Ready for the check.
    return figure


# The second picture: what a synthetic score is worth outside.
def transfer() -> Figure:
    """Draw the average miss on real reviews by kind of training data."""
    # The miss of the model that learned from invented text.
    miss = TRANSFER["synthetic_on_real"]["mae"]
    # The honest surprise of the study.
    title = f"Trained on synthetic text, the word model misses by {miss:.2f} stars on real reviews"
    # What to look at.
    how = "All bars use the same 964 real reviews. A shorter bar is better. The constant never reads the text."
    # Five bars, one per model.
    figure = Figure("transfer", title, "Chart of results", how, "Bars of the average miss on real reviews", 180)
    # Label, value and colour.
    rows = [
        # The bar to beat.
        ("Constant: always 4 stars", TRANSFER["constant"]["mae"], "external"),
        # A larger model does not save poor data.
        ("Language model, synthetic", LARGE["synthetic_on_real"]["mae"], "risk"),
        # The model of the first figure.
        ("Word model, synthetic", miss, "risk"),
        # Real labels change everything.
        ("Word model, real", TRANSFER["real_on_real"]["mae"], "core"),
        # A little better, and not proved.
        ("Language model, real", LARGE["mae"], "core"),
    ]
    # The engine draws the bars from zero.
    figure.bars(20, 8, 720, [(name, value, f"{value:.3f}", kind) for name, value, kind in rows], 215)
    # Ready for the check.
    return figure


# The question that a budget owner asks.
def labels() -> Figure:
    """Draw the average miss against the number of real labels."""
    # The curve and the reference.
    curve, flat = RESULTS["labels"], TRANSFER["synthetic_on_real"]["mae"]
    # The first size that is clearly better goes into the title.
    title = f"200 real labels beat 4,000 synthetic reviews: a miss of {curve[1]['mae']:.2f} against {flat:.2f} stars"
    # The steps are not even, and the reader must know it.
    how = "Each step to the right is the next size that was measured. Lower is better. Dashed: synthetic training."
    # A plot with room for the axis.
    figure = Figure("labels", title, "Chart of results", how, "Line of the miss by number of real labels", 325)
    # Position of the plot.
    x, y, w, h = 70.0, 40.0, 640.0, 225.0
    # The axis does not start at zero, so a line is used and not bars.
    low, high = 0.5, 1.2
    # Last position across.
    end = float(len(curve) - 1)
    # The sizes get equal steps, because most of the gain is in the first ones.
    ticks = [(index / end, f"{point['labels']:,}") for index, point in enumerate(curve)]
    # Marks of the miss.
    marks = [((value - low) / (high - low), f"{value:.1f}") for value in (0.5, 0.7, 0.9, 1.1)]
    # Grid and names of the axes.
    figure.axes(x, y, w, h, ticks, marks, "real labels used in training", "average miss in stars")
    # The reference comes first, so the curve lies on top.
    figure.line(x, y, w, h, [(0.0, flat), (end, flat)], "risk", (0.0, end), (low, high), dashed=True)
    # The measured points.
    points = [(float(index), float(point["mae"])) for index, point in enumerate(curve)]
    # The curve of real labels.
    figure.line(x, y, w, h, points, "core", (0.0, end), (low, high))
    # Height of the reference on the canvas.
    level = y + h - h * (flat - low) / (high - low)
    # Its name stands over the line.
    figure.text(x + w, level - 9, "synthetic training only", 13.5, KINDS["risk"], anchor="end")
    # A mark and a number for each point.
    for index, value in points:
        # Same scale as the line.
        px, py = x + w * index / end, y + h - h * (value - low) / (high - low)
        # A visible mark.
        figure.raw(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{KINDS["core"]}"/>')
        # Under the point, because the first one is close to the dashed line.
        figure.text(px, py + 24, words.say(f"{value:.2f}"), 13, bold=True, anchor="middle", guard=False)
    # Ready for the check.
    return figure


# The repair of the first version, side by side.
def split() -> Figure:
    """Draw the split of the first version and the split of today."""
    # The share of copies comes from the results.
    copied = RESULTS["ladder"][0]["copied"]
    # The finding with its number.
    title = f"Before, {copied:.0%} of the test texts had been read in training. Now none has"
    # Two columns, old and new.
    how = "Left: the first version. Right: now. Both follow the reviews from top to bottom."
    # Three rows of boxes.
    figure = Figure("split", title, "Before and after", how, "Two flows from reviews to training and test", 386)
    # The first version.
    figure.frame(10, 4, 360, 376, "Before: only products apart", "risk")
    # The same place on the right.
    figure.frame(390, 4, 360, 376, "Now: products and texts apart", "core")
    # Data and sides of the first version, title and text in turn.
    old = ["6,000 reviews", "only 160 texts", "knows all 160 texts", "the same 160 texts"]
    # What that test really measured.
    old += ["Measures memory", "kappa 0.955"]
    # The same places today.
    new = ["Reviews", "invented or real", "no copy of a test text", "keeps its natural mix"]
    # What the test measures now.
    new += ["Measures reading", "with an interval"]
    # Both columns have the same shape.
    for x, side, kind, icon, text in ((0, "old", "risk", "warning", old), (380, "new", "core", "tick", new)):
        # The data on top.
        figure.box(side, x + 90, 44, 200, 66, "source", text[0], text[1], icon="file")
        # The training side.
        figure.box(f"{side}_train", x + 25, 190, 160, 76, kind, "Training", text[2])
        # The test side.
        figure.box(f"{side}_test", x + 197, 190, 160, 76, kind, "Test", text[3])
        # What the score really measures.
        figure.box(f"{side}_score", x + 80, 306, 220, 62, kind, text[4], text[5], icon=icon)
        # Three products in four.
        figure.arrow(side, f"{side}_train", "3 in 4", out_at=0.25, side="left", via=150)
        # One product in four.
        figure.arrow(side, f"{side}_test", "1 in 4", out_at=0.75, via=150)
        # Training enters the score.
        figure.arrow(f"{side}_train", f"{side}_score", in_at=0.25, via=286)
        # The test enters the score.
        figure.arrow(f"{side}_test", f"{side}_score", in_at=0.75, via=286)
    # Ready for the check.
    return figure


# The shape of the data, and the only field that passes.
def record() -> Figure:
    """Draw the fields of a review and the door to the model."""
    # What a leak would buy on real data.
    leaks = RESULTS["leaks"]["public"]
    # From the honest score to the tempting one.
    honest, leaked = leaks["honest"]["kappa"], leaks["recommends_field"]["kappa"]
    # The temptation, with both numbers.
    lure = f"One forbidden field would lift kappa from {honest:.2f} to {leaked:.2f}"
    # The price of giving in.
    title = f"{lure}, and would be missing in production"
    # Colour explains the fields.
    how = "The table shows the stored fields. Only the text goes through the door to the model."
    # Three rows on the right.
    figure = Figure("record", title, "Data model", how, "Fields of a review and which one reaches the model", 344)
    # Field and meaning.
    rows = [
        # The one input.
        ("text", "what the customer wrote"),
        # The answer to predict.
        ("stars", "1 to 5, the answer"),
        # The leak of this case.
        ("recommends", "given with the stars"),
        # Used by the split only.
        ("product", "group for the split"),
        # Synthetic data only.
        ("second", "stars of a second person"),
        # Synthetic data only.
        ("traits", "irony, negation..."),
    ]
    # The table on the left.
    figure.table("review", 20, 10, 310, "data", "Review", rows)
    # The door on the right.
    figure.box("door", 480, 20, 250, 70, "control", "texts()", "the only way to a model", icon="shield", focus=True)
    # The model gets strings.
    figure.box("model", 480, 150, 250, 66, "app", "Word model", "words, pushes, four cuts", icon="graph")
    # The measures get the stars.
    figure.box("measure", 480, 272, 250, 62, "gold", "Measures", "miss, kappa, groups", icon="chart")
    # Only the text passes.
    figure.arrow("review", "door", "text", out="right", into="left", out_at=45 / 188)
    # The door feeds the model.
    figure.arrow("door", "model", "only text")
    # Answers of the model.
    figure.arrow("model", "measure", "ratings")
    # The other fields go around the model.
    figure.arrow("review", "measure", "all other fields", "bottom", "left", kind="external", dashed=True)
    # Ready for the check.
    return figure


# Who uses the system and what is outside.
def context() -> Figure:
    """Draw the people and the systems around the project."""
    # The promise of the design.
    title = "Everything runs on one computer; the two downloads are optional"
    # The usual reading of a context figure.
    how = "The mint box is this repository. Dashed arrows are optional and start only by an explicit command."
    # Three rows of boxes.
    figure = Figure("context", title, "System context (C4)", how, "People and systems around the project", 400)
    # The reader of the case.
    figure.box("reader", 40, 10, 220, 66, "person", "You", "terminal or browser", icon="person")
    # The person who gets the hard texts.
    figure.box("team", 500, 10, 220, 66, "person", "Service team", "reads the texts in doubt", icon="person")
    # Everything of this case is inside.
    figure.frame(20, 124, 720, 130, "Your computer", "core")
    # This repository in the middle.
    figure.box("case", 265, 156, 230, 76, "core", "Star rating case", "study, command, page", icon="window", focus=True)
    # The public corpus.
    figure.box("corpus", 30, 320, 270, 70, "external", "B2W-Reviews01", "corpus; a sample is in Git", icon="globe")
    # The model file.
    figure.box("hub", 460, 320, 270, 70, "external", "Hugging Face", "language model, 128 MB", icon="cloud")
    # Texts come in.
    figure.arrow("reader", "case", "a review", in_at=0.25, via=104)
    # Doubt goes out.
    figure.arrow("case", "team", "in doubt", out="top", into="bottom", out_at=0.75, via=104)
    # The sample can be made again.
    figure.arrow("corpus", "case", "repeat the sample", "top", "bottom", in_at=0.25, via=286, dashed=True)
    # The optional model.
    figure.arrow("hub", "case", "download", "top", "bottom", in_at=0.75, via=286, dashed=True)
    # Ready for the check.
    return figure


# The parts of the program and the way of the data.
def containers() -> Figure:
    """Draw the modules from the data to the page."""
    # The property that keeps the study honest.
    title = "One study writes the numbers; figures, page and README only read them"
    # Down means "is used by".
    how = "Boxes are modules or files. Follow the arrows down, from the data to what you read."
    # Six rows of boxes.
    figure = Figure("containers", title, "Containers and data flow (C4)", how, "Modules from data to page", 640)
    # Data that we invent.
    figure.box("made", 30, 10, 220, 70, "source", "generator.py", "8 levels of realism", icon="layers")
    # Data from real customers.
    figure.box("real", 510, 10, 220, 70, "source", "public.py", "4,017 real reviews", icon="file")
    # Both kinds follow the same rule.
    figure.box("split", 270, 126, 220, 76, "control", "split.py", "no shared product or text", icon="shield")
    # The simple model.
    figure.box("words", 30, 256, 220, 76, "core", "models.py", "words, pushes, four cuts", icon="graph", focus=True)
    # The optional model.
    figure.box("large", 510, 256, 220, 76, "external", "language_model.py", "optional, same four cuts", icon="cloud")
    # The study runs everything.
    figure.box("study", 30, 386, 220, 70, "app", "study.py", "every experiment", icon="code")
    # The cost of an answer.
    figure.box("cost", 510, 386, 220, 70, "app", "measure.py", "time, memory and size", icon="clock")
    # The numbers are files.
    figure.box("numbers", 270, 480, 220, 62, "data", "Two JSON files", "the only source of numbers", icon="database")
    # What people read.
    figure.box("page", 270, 576, 220, 58, "gold", "Page and README", "tests compare them", icon="window")
    # Invented text enters the split.
    figure.arrow("made", "split", "", "bottom", "left")
    # Real text enters the same split.
    figure.arrow("real", "split", "", "bottom", "right")
    # Texts for the word model.
    figure.arrow("split", "words", "texts", out_at=0.25, via=230)
    # Texts for the language model.
    figure.arrow("split", "large", "texts", out_at=0.75, via=230)
    # Ratings go to the study.
    figure.arrow("words", "study", "ratings")
    # Ratings go to the measurement.
    figure.arrow("large", "cost", "ratings")
    # Results are equal on every machine.
    figure.arrow("study", "numbers", "results", "bottom", "left", side="below")
    # The cost belongs to one machine.
    figure.arrow("cost", "numbers", "costs", "bottom", "right", side="below")
    # Everything else only reads.
    figure.arrow("numbers", "page")
    # Ready for the check.
    return figure


# One rating, step by step.
def rating() -> Figure:
    """Draw the calls behind one answer."""
    # The price of one answer comes from the measurement.
    cost = MEASURED["models"]["words"]["median_ms"]
    # The time belongs to one machine, and the key says it.
    title = f"One answer takes {cost:.3f} ms, and its reasons are the sum itself"
    # Machine and date are part of the number.
    how = f"Read from top to bottom. Dashed lines are answers. Median time on an Apple M4, {MEASURED_ON}."
    # Seven rows of messages.
    figure = Figure("rating", title, "Sequence", how, "Calls between person, command, model and rule", 412)
    # The person and the program that answers.
    front = [("you", "You", "person"), ("app", "app.py", "app")]
    # The arithmetic and the rule stay apart, so each can change alone.
    actors = [*front, ("model", "Model", "core"), ("rule", "Doubt rule", "control")]
    # From, to, words and style.
    messages = [
        # The question comes first.
        ("you", "app", "one review", "call"),
        # Only the text.
        ("app", "model", "text only", "call"),
        # The sum is the model.
        ("model", "model", "add the pushes of the known words", "core"),
        # Four cuts give five chances.
        ("model", "app", "stars, 5 chances", "reply"),
        # May we answer?
        ("app", "rule", "expected miss, known words", "call"),
        # The rule can refuse.
        ("rule", "app", "answer, or ask a person", "reply"),
        # The person sees the reasons.
        ("app", "you", "stars, reasons", "reply"),
    ]
    # The engine places everything.
    sequence(figure, actors, messages)
    # Ready for the check.
    return figure


# What happens when the language of the customers changes.
def drift() -> Figure:
    """Draw the life of a text and the way back from failure."""
    # Known words when the shop changed from the invented one to the real one.
    known = TRANSFER["synthetic_on_real"]["known"]
    # The signal that warns first, because it needs no labels.
    title = f"Known words warn first: they fell to {known:.0%} when the shop changed"
    # The loop is the lesson.
    how = "Boxes are states of a review. Red is the path of new words, gold the way back to health."
    # Four rows of boxes.
    figure = Figure("drift", title, "States, failure and recovery", how, "States of a review and the way back", 440)
    # The start of every text.
    figure.box("new", 265, 10, 230, 62, "source", "Review arrives", "only its text is used", icon="file")
    # Enough evidence to answer.
    figure.box("known", 30, 130, 220, 70, "core", "Words are known", "small expected miss", icon="tick")
    # Not enough evidence.
    figure.box("strange", 510, 130, 220, 70, "risk", "Words are new", "or the doubt is large", icon="warning")
    # The good end.
    figure.box("done", 30, 260, 220, 66, "gold", "Answered", "stars with reasons", icon="chart")
    # The safe end.
    figure.box("person", 510, 260, 220, 66, "person", "A person decides", "the stars become a label", icon="person")
    # The repair closes the loop.
    figure.box("train", 265, 366, 230, 66, "app", "Train again", "after about 200 new labels", icon="retry")
    # The normal way.
    figure.arrow("new", "known", "clear", out_at=0.25, via=100)
    # The failing way.
    figure.arrow("new", "strange", "in doubt", out_at=0.75, via=100, kind="risk")
    # Answer at once.
    figure.arrow("known", "done", "answer")
    # Never guess without evidence.
    figure.arrow("strange", "person", "ask", kind="risk")
    # Labels are collected.
    figure.arrow("person", "train", "labels", "bottom", "right", kind="gold", side="below")
    # The new model knows the words; the free middle column keeps the line clear.
    figure.arrow("train", "known", "new model", "top", "right", kind="gold")
    # Ready for the check.
    return figure


# When a larger model is worth its price.
def larger() -> Figure:
    """Draw the decision between data, a simple model and a larger model."""
    # The paired difference with its interval.
    gain = LARGE["gain_over_words"]
    # The cost ratio.
    ratio = LARGE["median_ms"] / MEASURED["models"]["words"]["median_ms"]
    # The price in time.
    price = f"The language model takes {ratio:.0f} times longer"
    # Price and gain belong in one sentence.
    title = f"{price} and saves {gain['stars']:.3f} stars, which is not proved"
    # The interval contains zero.
    how = f"Start at the top and follow the answers. 95% interval of the gain: {gain['low']:.3f} to {gain['high']:.3f} stars."
    # Four rows of boxes.
    figure = Figure("larger", title, "Decision", how, "Questions before paying for a larger model", 430)
    # The first question is about data.
    figure.box("real", 30, 10, 330, 70, "control", "Do you have 200 real labels?", "invented text does not count")
    # Labels come before models.
    figure.box("label", 470, 10, 260, 70, "source", "Label real reviews", "the best return of all", icon="person")
    # The second question is about the bar.
    ask, rule = "Is the word model better than the constant?", "on new products, with an interval"
    # It decides whether the problem can be learned at all.
    figure.box("bar", 30, 130, 330, 70, "control", ask, rule)
    # Something is wrong with the data.
    figure.box("fix", 470, 130, 260, 70, "risk", "Check labels and split", "no model will repair them", icon="warning")
    # The third question is about the gain.
    figure.box("gain", 30, 250, 330, 70, "control", "Is the gain of a larger one proved?", "interval above zero")
    # Where this case ends today.
    figure.box("simple", 470, 250, 260, 70, "core", "Keep the word model", "this case, today", icon="tick", focus=True)
    # The larger model with its duties.
    figure.box("large", 30, 366, 330, 58, "gold", "Pay for the larger model", "and measure the cost again")
    # No labels yet.
    figure.arrow("real", "label", "no", "right", "left")
    # Go on with labels.
    figure.arrow("real", "bar", "yes")
    # The bar was not beaten.
    figure.arrow("bar", "fix", "no", "right", "left")
    # The bar was beaten.
    figure.arrow("bar", "gain", "yes")
    # The interval contains zero.
    figure.arrow("gain", "simple", "no", "right", "left")
    # The interval stays above zero.
    figure.arrow("gain", "large", "yes")
    # Ready for the check.
    return figure


# A promise is worth what it keeps.
def calibration() -> Figure:
    """Draw promised against observed for two models on real reviews."""
    # Both on the same real test side.
    real, invented = TRANSFER["real_on_real"]["calibration"], TRANSFER["synthetic_on_real"]["calibration"]
    # The gap is the average distance to the diagonal.
    title = f"Trained on synthetic text, the model promises too much: a gap of {invented['gap']:.2f} against {real['gap']:.2f}"
    # Under the line means too sure.
    how = "Each point is a fifth of the reviews. On the dashed line a promise is kept; under it the model is too sure."
    # A square plot with a key.
    figure = Figure("calibration", title, "Chart of results", how, "Promised and observed share of right answers", 396)
    # Position of the plot.
    x, y, w, h = 70.0, 40.0, 400.0, 300.0
    # Marks from zero to one.
    ticks = [(value / 4, f"{value / 4:.0%}") for value in range(5)]
    # The same marks on both axes.
    figure.axes(x, y, w, h, ticks, ticks, "promised chance of being right", "really right")
    # The full range on both axes.
    whole = (0.0, 1.0)
    # The perfect promise.
    figure.line(x, y, w, h, [(0.0, 0.0), (1.0, 1.0)], "external", whole, whole, dashed=True)
    # Data, colour, words and height of the key.
    lines = ((real, "core", "trained on real text", 110), (invented, "risk", "trained on synthetic text", 170))
    # One line per model.
    for data, kind, name, top in lines:
        # Pairs of promised and observed.
        points = [(float(said), float(was)) for said, was in data["points"]]
        # The line of this model.
        figure.line(x, y, w, h, points, kind, whole, whole)
        # A mark per point.
        for said, was in points:
            # Same scale as the line.
            figure.raw(f'<circle cx="{x + w * said:.1f}" cy="{y + h - h * was:.1f}" r="5" fill="{KINDS[kind]}"/>')
        # The key on the right.
        figure.text(495, top, name, 14, KINDS[kind], bold=True)
        # The gap sums up the line.
        figure.text(495, top + 20, f"average gap {data['gap']:.3f}", 13.5, INK_SOFT)
    # Ready for the check.
    return figure


# An average hides who pays.
def groups() -> Figure:
    """Draw the average miss in groups of real reviews."""
    # The nine groups with enough texts.
    rows = RESULTS["groups"]["public"]
    # The clearest difference.
    long, short = rows[2]["mae"], rows[0]["mae"]
    # Long texts have several opinions.
    title = f"Long reviews look hardest, {long:.2f} stars of miss against {short:.2f}, but the intervals still touch"
    # The interval is as important as the bar.
    how = "Bars show the average miss in stars, white lines the 95% interval. Lines that overlap prove no difference."
    # One row per group.
    figure = Figure("groups", title, "Chart of results", how, "Average miss in nine groups", 34 * len(rows) + 8)
    # Groups that are compared share a colour.
    colours = ("app", "app", "app", "core", "core", "data", "data", "source", "source")
    # One bar and one interval each.
    for index, (row, kind) in enumerate(zip(rows, colours, strict=True)):
        # Top of this row.
        y = 6 + 34 * index
        # Name of the group.
        figure.text(20, y + 16, row["group"], 13.5, INK_SOFT)
        # Number of texts, because small groups are uncertain.
        figure.text(290, y + 16, f"{row['reviews']}", 13.5, INK_SOFT, anchor="end")
        # Full scale is one star.
        width, left, right = (400 * row[name] for name in ("mae", "mae_low", "mae_high"))
        # The bar starts at zero.
        shape = f'x="305" y="{y}" width="{width:g}" height="22" rx="5"'
        # Colour by pair.
        figure.raw(f'<rect class="breathe" {shape} fill="{KINDS[kind]}" fill-opacity=".7"/>')
        # The interval lies over the bar.
        figure.raw(f'<path d="M{305 + left:g} {y + 11}H{305 + right:g}" stroke="#fff" stroke-width="2.4"/>')
        # The number stands after the interval.
        figure.text(315 + right, y + 16, f"{row['mae']:.2f}", 13.5, bold=True)
    # Ready for the check.
    return figure


# The order is the order of the page.
DRAWINGS = (ladder, transfer, labels, split, record, context, containers, rating, drift, larger, calibration, groups)
# What to take from each figure.
CAPTIONS = {
    # The problem in one picture.
    "ladder": "Eight levels of synthetic data. When readers disagree, no model can reach 1.00, because people do not either.",
    # The consequence on real text.
    "transfer": "The real judge. A larger model does not repair training text that is unlike the real one.",
    # The answer to predict.
    "labels": "What each real label buys. The first few hundred bring most of the gain.",
    # The first repair.
    "split": "Splitting by product was right but not enough: the same sentences were on both sides.",
    # The second repair.
    "record": "One function is the only door from the data to a model, and a test disturbs every other field.",
    # The view from outside.
    "context": "People and systems around the case.",
    # The view from inside.
    "containers": "The modules, and the way of every published number.",
    # The life of one answer.
    "rating": "What happens when you ask for one rating.",
    # Failure and recovery.
    "drift": "How a change of vocabulary is noticed and repaired.",
    # The choice of the model.
    "larger": "When a larger model is worth its price.",
    # Honesty of the chances.
    "calibration": "A model that has never seen real text does not know how little it knows.",
    # Who pays for the errors.
    "groups": "Real reviews in groups, with the number of texts. No difference between two groups is proved with this sample.",
}


# Numbers in tables have one form everywhere.
def ranged(row: dict[str, Any], name: str) -> str:
    """Return a value with its interval."""
    # A dash and no word, so the same cell serves both languages.
    return f"{row[name]:.3f} ({row[f'{name}_low']:.3f} – {row[f'{name}_high']:.3f})"


# The README and the page show the same table.
def result_rows() -> list[list[str]]:
    """Return the main table: model, training text, miss, kappa and time."""
    # The cost of each model.
    cost = MEASURED["models"]
    # Name, training text, scores and cost key.
    rows = [
        # The bar to beat.
        ("Constant, always 4 stars", "real", TRANSFER["constant"], "constant"),
        # Synthetic training, small model.
        ("Word model", "synthetic", TRANSFER["synthetic_on_real"], "words"),
        # Synthetic training, larger model.
        ("Language model (optional)", "synthetic", LARGE["synthetic_on_real"], "language_model"),
        # Real training, small model.
        ("Word model", "real", TRANSFER["real_on_real"], "words"),
        # Real training, larger model.
        ("Language model (optional)", "real", LARGE, "language_model"),
    ]
    # Every row ends with the time of its model.
    speed = {name: f"{cost[name]['median_ms']:.3f}" for name in cost}
    # One list of cells per row.
    return [[name, text, ranged(row, "mae"), ranged(row, "kappa"), speed[key]] for name, text, row, key in rows]


# Kappa with three ways to test the same model.
def leak_rows() -> list[list[str]]:
    """Return the honest test and two flattering ones, on both kinds of data."""
    # The three tests by name in the results.
    names = {
        # The test behind every published number.
        "honest": "Honest: split by product",
        # The easy test of many tutorials.
        "random_split": "Random split",
        # The forbidden field as one more word.
        "recommends_field": "With the field “recommends”",
    }
    # Synthetic first, real second.
    data = [RESULTS["leaks"][kind] for kind in ("synthetic", "public")]
    # One row per test.
    return [[text, *(ranged(part[key], "kappa") for part in data)] for key, text in names.items()]


# What it is worth to leave texts to a person.
def doubt_rows() -> list[list[str]]:
    """Return the share answered and the miss on both sides of the rule."""
    # Training text and test text.
    pairs = {
        # The score that a synthetic study would publish.
        "synthetic_on_synthetic": "synthetic → synthetic",
        # The same model outside its world.
        "synthetic_on_real": "synthetic → real",
        # The model that this case keeps.
        "real_on_real": "real → real",
    }
    # The rule for each pair.
    rules = [(text, TRANSFER[key]["abstention"]) for key, text in pairs.items()]
    # One row per pair.
    return [[text, f"{r['answered']:.1%}", f"{r['mae_answered']:.3f}", f"{r['mae_left']:.3f}"] for text, r in rules]


# What one answer costs on the measured machine.
def cost_rows() -> list[list[str]]:
    """Return time, memory and size of each model."""
    # Readable names of the models.
    names = {"constant": "Constant", "words": "Word model", "language_model": "Language model"}
    # The four columns.
    columns = ("median_ms", "p95_ms", "peak_memory_mb", "disk_mb")
    # One row per model.
    return [[text, *(f"{MEASURED['models'][key][column]:g}" for column in columns)] for key, text in names.items()]


# The content of the page, without any layout.
def content() -> Page:
    """Return every text of the page in English; the template translates it."""
    # The gain of the larger model.
    gain = LARGE["gain_over_words"]
    # The two misses of the second card.
    few, invented = RESULTS["labels"][1]["mae"], TRANSFER["synthetic_on_real"]["mae"]
    # The fall of the first card.
    fall = f"{TRANSFER['synthetic_on_synthetic']['kappa']:.2f} → {TRANSFER['synthetic_on_real']['kappa']:.2f}"
    # What the first number means.
    fell = "Agreement (kappa) of one model: on synthetic reviews, then on real ones"
    # What real labels buy.
    beat = f"Real reviews that beat 4,000 synthetic ones: a miss of {few:.2f} against {invented:.2f} stars"
    # Both ends of the interval, because zero lies between them.
    ends = f"The interval goes from {gain['low']:.3f} to {gain['high']:.3f}: not proved"
    # The defect that made the old score worthless.
    read = "Test texts that the model had already read in training: first version, then now"
    # The four numbers to remember, each with its source.
    numbers = [
        # What the synthetic score hides.
        (fall, fell, "results.json, transfer"),
        # The repair that works best.
        ("200 labels", beat, "results.json, labels"),
        # The price of size.
        (f"+{gain['stars']:.3f}", f"Stars gained by the language model. {ends}", "measured.json, one machine"),
        # The old defect and its repair.
        ("100% → 0%", read, "results.json, ladder"),
    ]
    # What a reader must not conclude.
    limits = [
        # The largest limit first.
        "The real reviews come from one Brazilian shop in 2018. Another shop or another year can give other numbers.",
        # The synthetic data flatters some groups.
        "The generator has only nine ironic sentences, so irony looks easier in the synthetic data than it is.",
        # An assumption, not a fact.
        "The share of readers who disagree (30%) is an assumption. The real corpus has one reader per review.",
        # A known weakness of adding words.
        "The word model adds up words. It misses irony and many negations, and it can be wrong and sure.",
        # The optional path.
        "The language model was measured on one Mac with Python 3.12. On 26 December 2026 its runtime had no package for Python 3.15.",
        # Privacy of the sample.
        "Personal data was removed from the real sample with patterns. A pattern is not a proof.",
    ]
    # File, choice and reason; the number is the start of the file name.
    decisions = [
        # Kept from the first version.
        ("0001-no-leakage", "Use the text and nothing else.", "The other fields know the answer or are personal."),
        # Kept and made stronger by 0004.
        ("0002-split-by-product", "Split by product.", "The question is how the model does on new products."),
        # Its form was replaced by 0005.
        ("0003-simple-model-first", "Start with a simple model.", "It sets the bar for larger models."),
        # The copied texts are the new part.
        ("0004-hash-split-without-copies", "Remove copied texts.", "The same sentences were on both sides."),
        # The form of the model.
        ("0005-ordered-stars", "One score and four cuts.", "Stars are ordered, and the sum explains itself."),
        # Who judges the models.
        ("0006-real-reviews-as-judge", "Judge on real reviews.", "A synthetic score says little about real text."),
        # The larger model stays outside the normal path.
        ("0007-optional-language-model", "Keep the language model optional.", "Its gain is not proved."),
        # The right to be silent.
        ("0008-abstain-when-in-doubt", "Leave texts in doubt to a person.", "They have twice the miss."),
    ]
    # Each language links to its own records.
    records = f"{REPOSITORY}/blob/main/docs/{'pt-BR/' if words.current == 'pt-BR' else ''}adr/"
    # Machine and date belong to the caption.
    machine = f"Cost of one answer on an Apple M4 with Python 3.12, {MEASURED_ON}. Other machines give other numbers."
    # Header of the main table.
    head = ["Model", "Training text", "Average miss in stars (95% interval)", "Kappa (95% interval)", "ms per text"]
    # The tables in reading order.
    results = [
        # Quality of all models.
        ("Every row uses the same 964 real reviews, of 455 products that no model has seen.", head, result_rows()),
        # What mistakes pretend to buy.
        ("Kappa of the word model with three ways to test it.", ["Test", "Synthetic", "Real"], leak_rows()),
        # What the doubt is worth.
        ("The doubt rule.", ["Training → test", "Answered", "Miss, answered", "Miss, left out"], doubt_rows()),
        # What an answer costs.
        (machine, ["Model", "Median ms", "Slowest 5%, ms", "Peak memory, MB", "Files, MB"], cost_rows()),
    ]
    # What the borrowed picture means here.
    lenses = "Two lenses show one street in two moods. In the same way, two people read one review and give different stars, so their agreement is the ceiling for a model. The picture is from the author's article about two people who read the same data and decide differently."
    # The article is in Portuguese.
    article = "https://dev.to/sophie-pyxis/qualidade-quando-duas-pessoas-leem-os-mesmos-dados-e-chegam-a-decisoes-diferentes-32ep"
    # Fill in the template.
    return Page(
        # The name of the case.
        title="Star rating from review text",
        # Problem and answer.
        lead="How many stars did a customer give, if we only read the text? The first version of this case reached a kappa of 0.955, but it had already read every test sentence. This version shows how the score falls on honest data, what real labels buy, and when the model should stay silent.",
        # The link at the top.
        repo=REPOSITORY,
        # The night market.
        hero="hero",
        # The cards at the top.
        numbers=numbers,
        # Same order as the drawings.
        figures=[(draw.__name__, CAPTIONS[draw.__name__]) for draw in DRAWINGS],
        # The four files that decide the result.
        code=[f"src/review_rating/{name}.py" for name in ("records", "words", "split", "models")],
        # The four tables.
        results=results,
        # In plain sight.
        limits=limits,
        # Links to the records.
        decisions=[(file[:4], choice, reason, f"{records}{file}.md") for file, choice, reason in decisions],
        # The central trap in one line.
        simulator_title="Try to fool the model",
        # One picture helps; the others of the article repeat what the figures show.
        pictures=[("img/dev/two-lenses.jpeg", lenses, article)],
    )


# Returns the texts, so a test can compare them with the committed files.
def build() -> dict[Path, str]:
    """Return the text of every figure and of the page in the current language."""
    # Drawing also checks: a crossing stops the build, in both languages.
    drawn = [draw() for draw in (market, *DRAWINGS)]
    # Each language has its own folder.
    files = {words.figures_folder() / f"{figure.name}.svg": figure.svg() for figure in drawn}
    # The page includes the figures from the disk, so they are written first.
    for file, text in files.items():
        # The folder of the second language may be new.
        file.parent.mkdir(parents=True, exist_ok=True)
        # The same line ends on every system.
        file.write_text(text, encoding="utf-8", newline="\n")
    # The two word models of the simulator, written by the study.
    models = (DOCS / "site" / "models.json").read_text(encoding="utf-8").strip()
    # The mark stands in simulator.html.
    return files | {words.page_file(): render(content()).replace("MODELS_JSON", models)}


# Writes the files; the result is committed, so GitHub can show it.
def main() -> None:
    """Write figures and page in both languages, and list what has no translation."""
    # The kit decides which languages exist.
    for code in words.LANGUAGES:
        # Everything inside the block uses this language.
        with words.language(code):
            # Figures were written already; the page is new here.
            for file, text in build().items():
                # The folder of the second page may be new.
                file.parent.mkdir(parents=True, exist_ok=True)
                # The same line ends on every system.
                file.write_text(text, encoding="utf-8", newline="\n")
    # An empty dictionary means that both languages are complete.
    print(json.dumps(dict.fromkeys(words.missing, ""), indent=1, ensure_ascii=False))


# Runs only as a script, never on import.
if __name__ == "__main__":
    # No arguments are needed.
    main()
