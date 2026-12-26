"""Optional: rate reviews with a small language model that runs on this computer.

What it does: turns texts into vectors with a local ONNX file, then learns the same thresholds as the word model.
Who calls it: measure.py, and only when a person has installed requirements-lm.lock and downloaded the files.
What it returns: `VectorModel.rate()` gives the same `Rating` records as the word model.

    text -> tokenizer.json -> pieces -> model.onnx -> average of the piece vectors -> 384 numbers
                                                                                         |
                                             fit_thresholds() of models.py -> stars <----+

Nothing here is imported by the normal path. The download needs a clear request:
    python -m review_rating.language_model FOLDER
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# hashlib proves that the downloaded files are the ones that were measured.
import hashlib

# importlib loads the optional packages only when they are used.
import importlib

# sys gives the folder and the exit code.
import sys

# urllib downloads without one more package.
import urllib.request

# Sequence accepts lists and tuples without copying them.
from collections.abc import Sequence

# Frozen records make a trained model safe to share.
from dataclasses import dataclass

# Paths work the same on all systems.
from pathlib import Path

# Any is needed because the optional packages are not installed for the type check.
from typing import Any, Protocol

# numpy joins the vectors.
import numpy as np

# The thresholds and the training are shared with the word model.
from review_rating.models import Floats, Rating, Thresholds, fit_thresholds, summarise

# The named error of this project.
from review_rating.records import ReviewError

# A fixed revision: "main" could change tomorrow and the numbers with it.
SOURCE = (
    # The official page of the model, licence Apache-2.0.
    "https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    # The exact revision that was measured.
    "/resolve/e8f8c211226b894fcb81acc59f3b34ba3efd5f42/"
)
# Local name, remote name and checksum of each file; about 128 MB together.
FILES = {
    # The network with 8-bit weights, four times smaller than the original.
    "model.onnx": (
        # The name says arm64, but the publisher ships the same bytes for AVX-512.
        "onnx/model_qint8_arm64.onnx",
        # The checksum that the publisher shows.
        "783fea82d71a58179b830a4dbd2d58447e640609e98eedf9ffa12622d375a672",
    ),
    # The rules that cut words into pieces.
    "tokenizer.json": (
        # The name in the official repository.
        "tokenizer.json",
        # Measured after the download of 25 December 2026.
        "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8",
    ),
}


# Any encoder can take this place: the rest of the code asks only for this.
class Encoder(Protocol):
    """Turns texts into rows of numbers."""

    # One method is the whole contract.
    def encode(self, batch: Sequence[str]) -> Floats:
        """Return one row per text."""
        # The three dots mean that the real class writes this part.
        ...


# The file is used only when its content is the one that was measured.
def fingerprint(path: Path) -> str:
    """Return the SHA-256 of a file."""
    # Opened in binary, because line ends must not change.
    with path.open("rb") as file:
        # Reads in blocks, so a large file does not fill the memory.
        return hashlib.file_digest(file, "sha256").hexdigest()


# Called only from the command line, never by a test or by another module.
def download(folder: Path) -> None:
    """Fetch the two files and check them."""
    # Create the folder on the first run.
    folder.mkdir(parents=True, exist_ok=True)
    # Each file with its remote name and checksum.
    for name, (remote, expected) in FILES.items():
        # Where the file will live.
        target = folder / name
        # A good file is not downloaded twice.
        if target.is_file() and fingerprint(target) == expected:
            # Go to the next one.
            continue
        # Downloaded under another name, so a broken download is never used.
        partial = target.with_suffix(".partial")
        # Public file, no account needed.
        urllib.request.urlretrieve(SOURCE + remote, partial)
        # Compare before the file gets its real name.
        if fingerprint(partial) != expected:
            # Leave nothing dangerous behind.
            partial.unlink()
            # The person must know that nothing was installed.
            raise ReviewError(f"{name}: the checksum differs, so the file was deleted")
        # Rename is the last step.
        partial.replace(target)


# The adapter to one format; another format needs another class and nothing else.
class OnnxEncoder:
    """Runs a sentence encoder from two local files."""

    # Loading takes most of the time, so it happens once.
    def __init__(self, folder: Path) -> None:
        """Load the tokenizer and the network."""
        # The two packages are optional.
        try:
            # Runs the network on the processor.
            runtime: Any = importlib.import_module("onnxruntime")
            # Cuts words into pieces.
            tokenizers: Any = importlib.import_module("tokenizers")
        # Most readers will not have them.
        except ImportError as error:
            # Explain the way instead of showing a stack trace.
            raise ReviewError("the language model is optional: see docs/language-model.md to install it") from error
        # Both files must be the measured ones.
        for name, (_, expected) in FILES.items():
            # A missing file and a changed file have the same cure.
            if not (folder / name).is_file() or fingerprint(folder / name) != expected:
                # Give the command.
                raise ReviewError(f"{name} is missing or changed: run python -m review_rating.language_model {folder}")
        # The file itself says to cut at 128 pieces and to fill short texts; compile() is the 1.0 interface.
        self.tokenizer: Any = tokenizers.Tokenizer.from_file(str(folder / "tokenizer.json")).compile()
        # One thread gives a fair comparison with the word model.
        options: Any = runtime.SessionOptions()
        # Applies inside one operation of the network.
        options.intra_op_num_threads = 1
        # The processor only, so no graphics card is needed.
        self.session: Any = runtime.InferenceSession(
            # The network file.
            str(folder / "model.onnx"),
            # The thread setting above.
            options,
            # The name of the processor backend.
            providers=["CPUExecutionProvider"],
        )

    # Batches keep the memory small.
    def encode(self, batch: Sequence[str]) -> Floats:
        """Return one vector of length one per text."""
        # Collect the rows of each batch.
        rows: list[Floats] = []
        # Thirty-two texts at a time.
        for start in range(0, len(batch), 32):
            # Pieces and masks of this batch.
            pieces = self.tokenizer.encode_batch(list(batch[start : start + 32]))
            # Numbers of the pieces.
            ids = np.array([piece.ids for piece in pieces], dtype=np.int64)
            # One for a real piece, zero for filling.
            mask = np.array([piece.attention_mask for piece in pieces], dtype=np.int64)
            # The network also asks for a sentence number, which is always zero here.
            inputs = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            # One vector per piece.
            hidden = np.asarray(self.session.run(None, inputs)[0], dtype=np.float64)
            # Average of the real pieces, as the publisher describes.
            mean = (hidden * mask[:, :, None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            # Length one makes long and short texts comparable.
            rows.append(mean / np.linalg.norm(mean, axis=1, keepdims=True))
        # One table for all batches.
        return np.vstack(rows)


# Choosing a penalty reads the same texts many times, and reading is the slow part.
class Remembered:
    """Keeps the vector of each text, so the network reads it once."""

    # Wraps any encoder.
    def __init__(self, encoder: Encoder) -> None:
        """Start with an empty memory."""
        # Does the real work.
        self.encoder = encoder
        # Vector by text; used only for training and measuring, never in a service.
        self.memory: dict[str, Floats] = {}

    # The same contract as the wrapped encoder.
    def encode(self, batch: Sequence[str]) -> Floats:
        """Return one row per text and read only the new ones."""
        # A dictionary removes repeated texts and keeps the order; similar lengths together need less filling.
        new = sorted(dict.fromkeys(text for text in batch if text not in self.memory), key=len)
        # Nothing new means no call.
        if new:
            # Store one vector per new text.
            self.memory.update(zip(new, self.encoder.encode(new), strict=True))
        # In the order of the question.
        return np.vstack([self.memory[text] for text in batch])


# The same last step as the word model: only the reading is different.
@dataclass(frozen=True)
class VectorModel:
    """Adds learned pushes of the vector columns and cuts the sum into stars."""

    # Any object with encode().
    encoder: Encoder
    # One push per column.
    push: Floats
    # The four cuts on the line.
    thresholds: Thresholds

    # Same signature as the word model: texts and stars, and nothing else.
    @classmethod
    def fit(cls, encoder: Encoder, batch: Sequence[str], answers: Sequence[int], strength: float) -> VectorModel:
        """Learn the pushes on top of a frozen encoder."""
        # The encoder is not trained; it only reads.
        push, thresholds = fit_thresholds(encoder.encode(batch), answers, strength)
        # Ready to rate.
        return cls(encoder, push, thresholds)

    # The known share is always one, because pieces cover every text.
    def rate(self, batch: Sequence[str]) -> list[Rating]:
        """Rate each text."""
        # One score per text.
        scores = self.encoder.encode(batch) @ self.push
        # The same thresholds and the same summary as the word model.
        return [summarise(row, 1.0) for row in self.thresholds.chances(scores)]


# The download is a command of its own, so it never happens by surprise.
def main(arguments: list[str]) -> int:
    """Download the files into a folder and return the exit code."""
    # The folder is required.
    if len(arguments) != 1:
        # Show the size before anybody starts.
        print("Usage: python -m review_rating.language_model FOLDER   (downloads about 128 MB)")
        # Two is the usual code for a wrong command.
        return 2
    # Fetch and check.
    download(Path(arguments[0]))
    # Say where the files are.
    print(f"Ready in {arguments[0]}")
    # Zero tells the shell that it worked.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # Pass the words after the module name.
    sys.exit(main(sys.argv[1:]))
