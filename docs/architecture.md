**English** | [Português](pt-BR/architecture.md)

# Architecture: star rating from review text

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, a concern, and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Product owner | Is it useful, and what does it need from us? | [Real labels](#what-do-we-have-to-pay-for) |
| Data scientist | Is the score honest? | [Split](#is-the-score-honest), [calibration](#does-the-model-know-its-limits) |
| Engineer | Where does each number come from? | [Containers](#the-parts) |
| Privacy officer | Which data about people is used? | [Record](#what-reaches-the-model) |
| Operations | What happens when customers use new words? | [States](#failure-and-recovery) |
| Principal architect | When do we pay for a larger model? | [Decision](#when-to-use-a-larger-model) |

## The system from outside

![Everything runs on one computer; two downloads are optional](img/context.svg)

## The parts

![One study writes the numbers; figures, page and README only read them](img/containers.svg)

The rules (`records`, `words`, `split`, `models`, `metrics`) know no file, no network and no clock. The study and the page depend on them, never the other way round. A database or a web framework would add nothing here, so there is none: the whole state is one CSV file and two JSON files.

## What reaches the model

![Only the text goes through the door to the model](img/record.svg)

## Is the score honest?

![Before, all test texts had been read in training; now none has](img/split.svg)

## What do we have to pay for?

![200 real labels beat 4,000 synthetic reviews](img/labels.svg)

## One answer, step by step

![The calls behind one rating](img/rating.svg)

## Does the model know its limits?

![Trained on synthetic text, the model promises too much](img/calibration.svg)

![Average miss in nine groups of real reviews](img/groups.svg)

## Failure and recovery

![New words lead to a person, the person gives labels, and the model is trained again](img/drift.svg)

The share of known words needs no labels, so it is the first signal. It was 90% for real training on real text and 55% for synthetic training on real text.

## When to use a larger model

![Three questions before paying for a larger model](img/larger.svg)

## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | Best constant as the bar, interval over products | `test_the_word_model_beats_the_constant`, `test_measures_equal_scikit_learn` |
| Honest test | No shared product, no shared text | `test_no_test_text_was_seen_in_training`, `test_the_public_split_shares_nothing` |
| Confidentiality | One door that returns only text; no personal field in the sample | `test_other_fields_cannot_change_an_answer`, `test_the_public_sample_has_no_personal_fields` |
| Explainability | The sum is the explanation | `test_the_pushes_are_the_whole_answer` |
| Reliability | The model may refuse to answer | `test_a_text_without_known_words_gets_no_answer`, `test_the_doubt_finds_the_harder_texts` |
| Repeatability | Fixed seeds, hash split, locked packages | `test_the_published_result_can_be_repeated`, `test_a_product_keeps_its_side_when_data_arrives` |
| Performance | 0.033 ms per text and 0.16 MB on an Apple M4 | `docs/measured.json` |
| Isolation | No cloud library; tests cannot leave the computer | `test_the_network_is_refused`, `test_the_normal_path_loads_no_cloud_and_no_language_model` |
| Portability | Page and Python give the same answer | `test_the_simulator_rates_like_python` |

## What changes at ten times the volume

- Training reads the texts twice and keeps one sparse table in memory. 40,000 reviews fit on a laptop; we did not measure more than 6,000.
- The hash split needs no list, so it does not grow.
- The vocabulary grows. Raise the smallest number of texts per word before you buy memory.

## What this case does not reproduce

- A service: no login, no limit of requests, no latency of a network.
- Moderation: insults, spam and fake reviews are not detected.
- The process of labelling: how to write the instruction and how to measure two readers. The [article behind the picture in the page](https://dev.to/sophie-pyxis/qualidade-quando-duas-pessoas-leem-os-mesmos-dados-e-chegam-a-decisoes-diferentes-32ep) (in Portuguese) is about that.

No cloud path is included, because nothing here needs one.

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *The problem in one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| Tests and CI | G, Implementation Governance |
| *Time to change* in each record | H, Architecture Change Management |
