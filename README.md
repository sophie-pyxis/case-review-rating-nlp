![Speech bubbles pass through a prism and come out as four stars out of five](docs/img/hero.svg)

# Star rating from review text

Predicting a 1 to 5 rating from a Portuguese review, with an honest test.

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the legal technology sector. Rewritten from scratch with synthetic data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

## In one minute

Given only what a customer wrote, how many stars did they give? The hard part is not the model. It is not cheating: the field *recommends to a friend* is filled in with the rating, and the same product on both sides of the split makes the test easy. This project removes both and compares the result with a simple baseline.

### What reaches the model

![Only the text reaches the model, and products never cross the line](docs/img/split.svg)

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-no-leakage.md) | Use the text and nothing else | The other fields know the answer or are personal |
| [0002](docs/adr/0002-split-by-product.md) | Split by product | The question is how it does on new products |
| [0003](docs/adr/0003-simple-model-first.md) | Start with a simple model | It sets the bar that a larger model must beat |

### Is it better than doing nothing?

![The text cuts the mean error from 1.50 stars to 0.21](docs/img/score.svg)

## Results

On 6,000 synthetic reviews:

| Model | Mean error (stars) | Quadratic kappa | Macro F1 |
|---|---|---|---|
| Always the most common rating | 1.498 | 0.000 | 0.109 |
| Text model | 0.209 | 0.955 | 0.737 |

The reviews come from a small set of phrases, so real text will score much lower. The table checks the pipeline.

## Run it

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
review-rating
pytest
```

## Limits

- Never evaluated on real reviews in this version.
- No monitoring for new slang or products.

## Study it

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, C4 levels and quality attributes |
| [Decisions](docs/adr) | Context, decision, options refused and consequences |
| [Mentoring guide](docs/mentoring.md) | Questions for engineers and architects |
| [Sources](docs/references.md) | Papers, theses, books and standards behind the choices |

## Licence and credits

[MIT](LICENSE). Written by Sophie Pyxis. Work goes straight to `main` in small commits, and CI checks each one.
