**English** | [Português](README.pt-BR.md)

![Paper lanterns rise from a night market into five constellations, from one star to five](docs/img/hero.svg)

# Star rating from review text

Predicting a 1 to 5 rating from a Portuguese review, with an honest test. **[Open the interactive page](https://sophie-pyxis.github.io/case-review-rating-nlp/)** and try to fool the model.

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/case-review-rating-nlp/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/case-review-rating-nlp/pt/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-review-rating-nlp/ci.yml?branch=main&style=for-the-badge&label=tests&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-review-rating-nlp/actions/workflows/ci.yml)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the legal technology sector. Rewritten from scratch with synthetic and public data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

> **Why this repository was rebuilt.** It replaces an earlier version of mine. In 2026 I rebuilt the architecture, code, tests and documentation with the standards I learned in practice and now teach as a mentor. The result is a case to study, present and discuss.

## The problem in one minute

How many stars did a customer give, if we only read the text? The model is the easy part. The hard part is a test that you can believe.

The first version of this case reached a kappa of 0.955. Kappa is the agreement over chance; 1 is perfect. The score was worthless: the data had only 160 different texts, and **every test text had been read in training**. Splitting by product did not help, because the same sentences were on both sides.

This version starts again from that mistake:

- **Synthetic text says little about real text.** The same model falls from a kappa of 0.80 on synthetic reviews to 0.48 on real ones.
- **Real labels are worth more than invented ones.** 200 real labels beat 4,000 synthetic reviews.
- **A larger model did not prove its price.** A local language model saves 0.015 stars per review, with an interval that contains zero, and takes about 100 times longer.
- **A model should be able to stay silent.** The texts that it leaves to a person have twice the miss of the others.

![The agreement of one model falls when the synthetic text gets realistic](docs/img/ladder.svg)

## Run it

You need Python 3.12 or newer. No account, no key, no Docker. The first run downloads the locked packages.

```sh
make up                      # three rated texts, then the page on http://127.0.0.1:8160
python3 tasks.py up          # the same without make; on Windows: python tasks.py up
```

| Task | What it does |
|---|---|
| `python3 tasks.py rate "não gostei"` | Rates one text ("I did not like it") and shows the reasons |
| `python3 tasks.py test` | All tests, with the network blocked |
| `python3 tasks.py demo` | Every experiment, about 30 seconds; writes `docs/results.json` |
| `python3 tasks.py docs` | Draws the figures and both pages from the results |
| `python3 tasks.py measure` | Time and memory on your computer |
| `python3 tasks.py lint` | Style, types, and an explanation for every line |

The language model is optional: [how to install and measure it](docs/language-model.md).

## Results

Every row uses the same 964 real reviews, of 455 products that no model has seen. The miss is the average distance in stars (MAE); lower is better. Intervals draw whole products again 1,000 times.

| Model | Training text | Average miss in stars (95% interval) | Kappa (95% interval) | ms per text |
|---|---|---|---|---|
| Constant, always 4 stars | real | 1.324 (1.230 – 1.425) | 0.000 (0.000 – 0.000) | 0.004 |
| Word model | synthetic | 1.096 (1.034 – 1.159) | 0.480 (0.428 – 0.527) | 0.033 |
| Language model (optional) | synthetic | 1.303 (1.235 – 1.372) | 0.344 (0.296 – 0.390) | 3.211 |
| Word model | real | 0.648 (0.600 – 0.701) | 0.781 (0.751 – 0.810) | 0.033 |
| Language model (optional) | real | 0.634 (0.592 – 0.676) | 0.798 (0.773 – 0.821) | 3.211 |

The language model with real training is not proved better: compared on the same texts, its gain is 0.015 stars, with an interval from -0.037 to 0.062.

**Three ways to test the word model** (kappa). The random split and the forbidden field flatter it. On real data the random split adds almost nothing, because most products have one or two reviews.

| Test | Synthetic | Real |
|---|---|---|
| Honest: split by product | 0.803 (0.785 – 0.827) | 0.781 (0.751 – 0.810) |
| Random split | 0.884 (0.870 – 0.896) | 0.791 (0.766 – 0.816) |
| With the field “recommends” | 0.904 (0.894 – 0.918) | 0.852 (0.831 – 0.872) |

**The doubt rule.** The model answers when it knows at least one word and expects a small miss. The limit is chosen on training products, to keep about 80% of the texts.

| Training → test | Answered | Miss, answered | Miss, left out |
|---|---|---|---|
| synthetic → synthetic | 71.7% | 0.422 | 0.962 |
| synthetic → real | 54.7% | 0.882 | 1.355 |
| real → real | 74.6% | 0.505 | 1.069 |

**Cost of one answer** on an Apple M4 with Python 3.12, 26 December 2026. Other machines give other numbers.

| Model | Median ms | Slowest 5%, ms | Peak memory, MB | Files, MB |
|---|---|---|---|---|
| Constant | 0.004 | 0.005 | 86 | 0 |
| Word model | 0.033 | 0.079 | 87 | 0.16 |
| Language model | 3.211 | 10.273 | 753 | 127.5 |

![200 real labels beat 4,000 synthetic reviews](docs/img/labels.svg)

## Decisions

| Record | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-no-leakage.md) | Use the text and nothing else | The other fields know the answer or are personal |
| [0002](docs/adr/0002-split-by-product.md) | Split by product | The question is how the model does on new products |
| [0003](docs/adr/0003-simple-model-first.md) | Start with a simple model | It sets the bar for larger models |
| [0004](docs/adr/0004-hash-split-without-copies.md) | Split by a hash and remove copied texts | The same sentences were on both sides |
| [0005](docs/adr/0005-ordered-stars.md) | One score and four cuts | Stars are ordered, and the sum explains itself |
| [0006](docs/adr/0006-real-reviews-as-judge.md) | Judge on real reviews | A synthetic score says little about real text |
| [0007](docs/adr/0007-optional-language-model.md) | Keep the language model optional | Its gain is not proved |
| [0008](docs/adr/0008-abstain-when-in-doubt.md) | Leave texts in doubt to a person | They have twice the miss |

## Limits

- The real reviews come from one Brazilian shop in 2018. Another shop or another year can give other numbers.
- The generator has only nine ironic sentences, so irony looks easier in the synthetic data than it is.
- The share of readers who disagree (30%) is an assumption. The real corpus has one reader per review.
- The word model adds up words. It misses irony and many negations, and it can be wrong and sure.
- The language model was measured on one Mac with Python 3.12. On 26 December 2026 its runtime had no package for Python 3.15.
- Personal data was removed from the real sample with patterns. A pattern is not a proof.

## Read the code in this order

| File | What you learn |
|---|---|
| [records.py](src/review_rating/records.py) | The one door between the data and a model |
| [words.py](src/review_rating/words.py) | How a text becomes words and pairs |
| [split.py](src/review_rating/split.py) | A split that stays the same when data arrives |
| [models.py](src/review_rating/models.py) | The constant, and one score with four cuts |
| [metrics.py](src/review_rating/metrics.py) | Miss, kappa, intervals, honest chances and doubt |
| [generator.py](src/review_rating/generator.py) | Synthetic text in eight levels of realism |
| [study.py](src/review_rating/study.py) | Every experiment and every number |
| [language_model.py](src/review_rating/language_model.py) | The adapter for a local language model |

Documents: [architecture](docs/architecture.md), [mentoring guide](docs/mentoring.md) (with the same ideas in other repositories), [sources](docs/references.md), [language model](docs/language-model.md).

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/hero.svg" width="100%" alt="Three identical letters fly into a glowing dial and a single seal comes out"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api">Credit scoring API</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/lol-win-prediction"><img src="https://raw.githubusercontent.com/sophie-pyxis/lol-win-prediction/main/docs/img/hero.svg" width="100%" alt="Two mirrored constellations of five abstract sigils face each other over a glowing river"></a><br><b><a href="https://github.com/sophie-pyxis/lol-win-prediction">Win prediction from LoL line-ups</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/sopa-ontology-graph"><img src="https://raw.githubusercontent.com/sophie-pyxis/sopa-ontology-graph/main/docs/img/hero.svg" width="100%" alt="At night by a harbour, papers fall into a glowing pot of letter soup, and the steam becomes a constellation of linked facts"></a><br><b><a href="https://github.com/sophie-pyxis/sopa-ontology-graph">SOPA Ontology Graph</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence and credits

The code is [MIT](LICENSE). Written by Sophie Pyxis. **The folder `data/public` has another licence:** it is a sample of B2W-Reviews01 by B2W Digital, under CC BY-NC-SA 4.0, for non-commercial use only. Its [README](data/public/README.md) gives the credit and lists the changes.
