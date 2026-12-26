"""The command line of this case: rate a text, or open the page with the simulator.

What it does: trains the word model on the real sample, explains one answer, or serves docs/ on this computer.
Who calls it: `python tasks.py up` and `python tasks.py rate "text"`.
What it returns: an exit code; text on the screen; a local page until Ctrl+C.

    rate "não gostei" (I did not like it) -> train_words(real reviews) -> stars, doubt, pushes -> screen
    up                -> the same for three examples -> http://127.0.0.1:8160 -> docs/index.html
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# partial fixes the folder of the small web server.
import functools

# The web server of Python is enough for files on one computer.
import http.server

# sys gives the arguments and the exit code.
import sys

# Paths work the same on all systems.
from pathlib import Path

# The rule that decides between an answer and a person.
from review_rating.metrics import answers

# The model that gives and explains the stars.
from review_rating.models import WordModel

# The real reviews, which are the training data of this command.
from review_rating.public import read_reviews

# The named error becomes a short message.
from review_rating.records import ReviewError

# The same split and training as the published numbers.
from review_rating.split import by_product

# Tuning, training and limit in one call.
from review_rating.study import train_words

# The page and its pictures.
DOCS = Path(__file__).resolve().parents[2] / "docs"
# Tried in order, so a second copy of the project can run at the same time.
PORTS = range(8160, 8170)
# "Arrived fast, very good, I recommend it", "great for people who like to get angry", and no real word.
EXAMPLES = ("Chegou rápido, muito bom, recomendo", "Ótimo para quem gosta de passar raiva", "Zzzz qwerty")


# A person needs the answer, the doubt and the reasons.
def explain(model: WordModel, limit: float, text: str) -> str:
    """Return the answer for one text in three lines."""
    # One text in, one rating out.
    rating = model.rate([text])[0]
    # The strongest words first, whatever their direction.
    pushes = sorted(model.pushes(text).items(), key=lambda item: -abs(item[1]))[:5]
    # A sign shows the direction.
    reasons = ", ".join(f"{term} {push:+.2f}" for term, push in pushes) or "no known word"
    # Plural only when it is needed.
    given = f"{rating.stars} star{'s' if rating.stars > 1 else ''}"
    # The rule may refuse to answer.
    verdict = given if answers(rating, limit) else f"ask a person (best guess {given})"
    # The expected miss uses the same unit as the results.
    return f'"{text}"\n  {verdict}, expected miss {rating.expected_error:.2f} stars\n  words that push: {reasons}'


# Training takes about a second, so no model file has to be kept.
def trained() -> tuple[WordModel, float]:
    """Train on the training side of the real sample."""
    # The test side stays out, so the published error describes this very model.
    return train_words(by_product(read_reviews())[0])


# Files only, on this computer only.
def serve() -> None:
    """Serve the docs folder until Ctrl+C."""
    # The folder is fixed, so no other file can be asked for.
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    # The first free port wins.
    for port in PORTS:
        # A busy port raises an error.
        try:
            # 127.0.0.1 cannot be reached from the network.
            server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
        # Somebody else uses this port.
        except OSError:
            # Try the next one.
            continue
        # The block closes the port at the end.
        with server:
            # flush shows the address at once, also inside other tools.
            print(f"Page: http://127.0.0.1:{port}   (Ctrl+C stops it)", flush=True)
            # Runs until Ctrl+C.
            server.serve_forever()
        # Only one server is needed.
        return
    # All ten ports are busy.
    raise ReviewError(f"ports {PORTS[0]} to {PORTS[-1]} are busy: stop another copy first")


# The entry point of the package.
def main(arguments: list[str]) -> int:
    """Run `up` or `rate TEXT` and return the exit code."""
    # Known problems become one line for the person.
    try:
        # A text to rate.
        if arguments[:1] == ["rate"] and len(arguments) == 2:
            # Train, then explain one answer.
            print(explain(*trained(), arguments[1]))
        # Examples first, then the page.
        elif arguments == ["up"]:
            # One model serves the three examples.
            model, limit = trained()
            # Show what an answer looks like.
            print("\n".join(explain(model, limit, text) for text in EXAMPLES))
            # Then stay with the page.
            serve()
        # Anything else is a typing mistake.
        else:
            # Show the two forms.
            print('Usage: python -m review_rating.app up | rate "text of the review"')
            # Two is the usual code for a wrong command.
            return 2
    # Raised by this project on purpose.
    except ReviewError as error:
        # The sentence without the stack trace.
        print(f"Error: {error}", file=sys.stderr)
        # One tells the shell that it failed.
        return 1
    # Zero tells the shell that it worked.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # Pass the words after the module name.
    sys.exit(main(sys.argv[1:]))
