# Architecture: Star rating from review text

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Product owner | Is it useful? | Is it better than doing nothing? |
| Data scientist | Is the score honest? | What reaches the model |
| Privacy officer | Which personal data is used? | What reaches the model |
| Principal architect | When do we pay for more? | When to use a larger model |

### When to use a larger model

![Climb one step only when the previous one is measured](img/ladder.svg)

### Four ways to fool yourself

![Four leaks make a weak model look strong](img/leaks.svg)

## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | Baseline, grouped split, ordinal metric | `test_the_text_model_beats_the_baseline` |
| Confidentiality | Personal fields never reach the model | `test_only_the_text_is_used` |
| Reliability | Fixed seeds | Tests |

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |

