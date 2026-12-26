"""Measure what one answer costs: time, memory and disk, with the quality beside it.

What it does: trains each model once, then rates the real test texts one by one in a fresh process.
Who calls it: `python tasks.py measure`; docs/language-model.md shows the call with the language model.
What it returns: docs/measured.json, with the machine and the date, because these numbers change per computer.

    train -> saved file -> fresh process: load, rate one text at a time -> ms, MB -> docs/measured.json
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The date belongs to the measurement.
import datetime

# json is the format of the file and of the answer of the fresh process.
import json

# platform names the machine.
import platform

# subprocess gives each model its own memory.
import subprocess

# sys gives the arguments and the running Python.
import sys

# A folder that is deleted at the end.
import tempfile

# perf_counter is the clock for short times.
import time

# Paths work the same on all systems.
from pathlib import Path

# Any describes the nested JSON.
from typing import Any

# numpy sorts the times and stores the pushes.
import numpy as np

# The hardest synthetic data, for the question of transfer.
from review_rating.generator import Level, write_reviews

# The optional reader and the model on top of it.
from review_rating.language_model import OnnxEncoder, Remembered, VectorModel

# Calibration and the abstention rule.
from review_rating.metrics import abstention, gain, limit_for, reliability

# The two models that need no download.
from review_rating.models import Constant, Rating, Thresholds, WordModel

# The real reviews.
from review_rating.public import read_reviews

# The two readers of a review.
from review_rating.records import Review, stars, texts

# The honest split.
from review_rating.split import by_product

# The same scoring and training as the study.
from review_rating.study import measure, train_words

# Kept apart from docs/results.json, which must be equal on every machine.
MEASURED = Path(__file__).resolve().parents[2] / "docs" / "measured.json"
# Texts for the clock: enough for a stable median.
TIMED = 300


# Load one saved model; the fresh process and nobody else calls this.
def load(name: str, folder: Path, files: Path | None) -> Any:
    """Return a model that has rate()."""
    # The word model is one JSON file.
    if name == "words":
        # The same loader as the browser test.
        return WordModel.load((folder / "words.json").read_text(encoding="utf-8"))
    # The language model needs its two files and a small head.
    if name == "language_model" and files is not None:
        # The head was saved by numpy.
        saved = np.load(folder / "head.npz")
        # The cuts travel as an array.
        return VectorModel(OnnxEncoder(files), saved["push"], Thresholds(tuple(saved["cuts"].tolist())))
    # The constant shows the cost of Python itself.
    return Constant((0.2, 0.2, 0.2, 0.2, 0.2))


# Peak memory of this process in megabytes.
def peak_memory() -> float:
    """Return the peak memory, or zero where the system does not tell."""
    # The module exists on macOS and Linux only.
    if sys.platform == "win32":
        # Zero is shown as "not measured".
        return 0.0
    # Imported here, because the import fails on Windows.
    import resource

    # Bytes on macOS, kilobytes on Linux.
    unit = 1e6 if sys.platform == "darwin" else 1e3
    # The highest value since the process started.
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / unit


# Runs in the fresh process.
def probe(name: str, folder: Path, files: Path | None) -> dict[str, float]:
    """Rate texts one at a time and return the cost."""
    # The real test texts.
    batch = texts(by_product(read_reviews())[1])[:TIMED]
    # Loading is measured apart, because it happens once.
    start = time.perf_counter()
    # The saved model.
    model = load(name, folder, files)
    # Seconds until the first answer is possible.
    loading = time.perf_counter() - start
    # The first call prepares caches, so it is not counted.
    model.rate(batch[:1])
    # Milliseconds per text.
    spent: list[float] = []
    # One by one, as a service would do.
    for text in batch:
        # The clock before.
        start = time.perf_counter()
        # One answer, thrown away.
        model.rate([text])
        # The clock after, in milliseconds.
        spent.append((time.perf_counter() - start) * 1000)
    # Median and slow end; the average would hide the slow end.
    middle, slow = np.percentile(spent, [50, 95])
    # Rounded to what the clock can really show.
    cost = {"load_s": round(loading, 3), "median_ms": round(float(middle), 3), "p95_ms": round(float(slow), 3)}
    # Memory comes last, when the peak has passed.
    return cost | {"peak_memory_mb": round(peak_memory())}


# A fresh process per model, or the memory of one would be charged to the next.
def cost_of(name: str, folder: Path, files: Path | None) -> dict[str, float]:
    """Run the probe in a new Python and return its answer."""
    # The same Python, with the hidden option of this module.
    command = [sys.executable, "-m", "review_rating.measure", "--probe", name, str(folder), str(files or "")]
    # A failure must stop the measurement.
    done = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8")
    # The probe prints one JSON line.
    result: dict[str, float] = json.loads(done.stdout)
    # Ready to join the quality.
    return result


# Quality on the same texts for every model.
def quality(test: list[Review], ratings: list[Rating], limit: float) -> dict[str, Any]:
    """Return score, calibration and the effect of the doubt."""
    # The interval comes with the score.
    result: dict[str, Any] = dict(measure(test, ratings))
    # How honest the chances are.
    result["calibration_gap"] = reliability(stars(test), ratings)["gap"]
    # What the doubt is worth.
    return result | {"abstention": abstention(stars(test), ratings, limit)}


# The language model gets the same care: penalty and limit chosen on held products.
def train_vectors(train: list[Review], files: Path) -> tuple[VectorModel, float]:
    """Return the language model with its abstention limit."""
    # Loaded once for all fits, and each text is read once.
    encoder = Remembered(OnnxEncoder(files))
    # The same inner split as the word model.
    inner, held = by_product(train, "tune")
    # Vectors need other penalties than words.
    models = [VectorModel.fit(encoder, texts(inner), stars(inner), strength) for strength in (1e-5, 1e-4, 1e-3)]
    # The smallest average miss on the held products wins.
    misses = [measure(held, model.rate(texts(held)))["mae"] for model in models]
    # The winning penalty.
    strength = (1e-5, 1e-4, 1e-3)[misses.index(min(misses))]
    # The limit for the doubt, from the same held products.
    limit = limit_for(models[misses.index(min(misses))].rate(texts(held)))
    # One last training on everything.
    return VectorModel.fit(encoder, texts(train), stars(train), strength), limit


# One run writes one file with one machine and one date.
def run(files: Path | None) -> dict[str, Any]:
    """Measure the constant, the word model and, when it is there, the language model."""
    # The real reviews, split as everywhere.
    train, test = by_product(read_reviews())
    # Bytes to megabytes.
    mega = 1e6
    # The result by model name.
    models: dict[str, Any] = {}
    # The folder disappears when the block ends.
    with tempfile.TemporaryDirectory() as name:
        # As a path.
        folder = Path(name)
        # The constant is one number.
        constant = Constant.fit(stars(train)).rate(texts(test))
        # No doubt rule: it never reads.
        models["constant"] = quality(test, constant, 9.0) | cost_of("constant", folder, None) | {"disk_mb": 0.0}
        # The word model with its own limit.
        words, limit = train_words(train)
        # Saved as the browser sees it.
        (folder / "words.json").write_text(words.export(), encoding="utf-8")
        # Size of the saved file.
        disk = round((folder / "words.json").stat().st_size / mega, 2)
        # Quality and cost side by side.
        models["words"] = quality(test, words.rate(texts(test)), limit)
        # The cost comes from a fresh process.
        models["words"] |= cost_of("words", folder, None) | {"disk_mb": disk}
        # Only when a person gave the folder with the files.
        if files is not None:
            # Training reads every text once per fit.
            vectors, limit = train_vectors(train, files)
            # The head is tiny next to the network.
            np.savez(folder / "head.npz", push=vectors.push, cuts=np.array(vectors.thresholds.cuts))
            # Size of the two downloaded files.
            disk = round(sum(path.stat().st_size for path in files.iterdir()) / mega, 1)
            # Quality and cost side by side.
            ratings = vectors.rate(texts(test))
            # The same measures as the word model.
            models["language_model"] = quality(test, ratings, limit)
            # Both models answer the same texts, so the difference has its own interval.
            old, new = ([rating.stars for rating in answer] for answer in (words.rate(texts(test)), ratings))
            # Stars saved per text by the larger model.
            models["language_model"]["gain_over_words"] = gain(stars(test), old, new, [r.product for r in test])
            # Does a model that has read many languages need fewer real labels?
            invented, _ = by_product(write_reviews(Level.NEW_WORDS))
            # Trained on invented text only, with the same steps.
            distant, _ = train_vectors(invented, files)
            # Judged on the real test texts.
            models["language_model"]["synthetic_on_real"] = measure(test, distant.rate(texts(test)))
            # The cost comes from a fresh process.
            models["language_model"] |= cost_of("language_model", folder, files) | {"disk_mb": disk}
    # Name the system in a way that a reader knows.
    machine = f"{platform.system()} {platform.machine()}"
    # The date of this computer.
    today = datetime.date.today().isoformat()
    # Everything that a reader needs to judge the numbers.
    return {"machine": machine, "python": platform.python_version(), "date": today, "models": models}


# Two uses: the public command and the hidden probe.
def main(arguments: list[str]) -> int:
    """Run the measurement, or the probe in the fresh process."""
    # The hidden option comes from cost_of().
    if arguments[:1] == ["--probe"]:
        # Name, folder and optional folder of the language model.
        name, folder, files = arguments[1:4]
        # One JSON line for the parent.
        print(json.dumps(probe(name, Path(folder), Path(files) if files else None)))
        # Zero tells the parent that it worked.
        return 0
    # The optional argument is the folder of the language model.
    result = run(Path(arguments[0]).resolve() if arguments else None)
    # A run without the language model must not erase its measured numbers.
    target = MEASURED if arguments else MEASURED.with_name("measured-local.json")
    # Readable JSON gives small differences in Git.
    target.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    # One line per model.
    for name, row in result["models"].items():
        # The columns that people ask for first.
        print(f"{name:<16} MAE {row['mae']:.3f}  kappa {row['kappa']:.3f}  {row['median_ms']:.3f} ms per text")
    # Say where the rest is.
    print(f"Written: {target}")
    # Zero tells the shell that it worked.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # Pass the words after the module name.
    sys.exit(main(sys.argv[1:]))
