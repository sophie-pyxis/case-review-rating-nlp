**English** | [Português](../pt-BR/adr/0008-abstain-when-in-doubt.md)

# 0008: Leave texts in doubt to a person

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 gave a rating to every text, even to an empty one. A wrong rating costs more than no rating when it starts an action, such as closing a complaint.

## Decision

The model answers only when both hold:

1. It knows at least one word of the text.
2. Its own expected miss is under a limit. The limit is chosen on training products and keeps about 80% of them.

Everything else goes to a person, and the stars of the person become a new label.

## Options refused

- A limit on the highest chance: with five ordered stars, 40% for four and 40% for five is not a doubt that matters.
- A fixed limit: it would mean something else after each training.

## Consequences

- On real reviews the model answers 74.6% of the texts with a miss of 0.505. The texts left out have 1.069.
- The rule trusts the chances of the model. Trained on synthetic text, the model promises too much, with a gap of 0.198 against 0.041. The rule is weaker there.
- The rule does not find texts that are wrong and sure, such as irony. Try them in the simulator.
- The share that goes to people is a business choice. It decides how many people you need.

## Time to change

When the share of answered texts falls below 70% for a week, the vocabulary has changed: label about 200 texts and train again.

## Sources

- Chow (1970). [On optimum recognition error and reject tradeoff](https://doi.org/10.1109/TIT.1970.1054406).
- Guo, Pleiss, Sun and Weinberger (2017). [On calibration of modern neural networks](https://proceedings.mlr.press/v70/guo17a.html).
