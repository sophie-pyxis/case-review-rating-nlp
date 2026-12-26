**English** | [Português](../pt-BR/adr/0003-simple-model-first.md)

# 0003: Start with a simple model

**Status:** accepted; the form of the model is superseded by [0005](0005-ordered-stars.md) | **Architect:** Sophie Pyxis

## Context

Large language models can do this task, at a higher cost. Without a simple model nobody can say what the higher cost buys.

## Decision

Use words and pairs of words. Keep common words such as "não" (not), so that "não recomendo" (I do not recommend it) survives. Measure the average miss in stars and the quadratic kappa, which punishes a miss by four stars sixteen times more than a miss by one.

Compare with the best constant. Version 1 used the most common rating, five stars, with a miss of 1.498. The middle rating, four stars, misses by 1.247 on the same data, so the gain was overstated.

## Options refused

- Start with a large model: no reference to judge the gain.
- Accuracy as the measure: it treats all misses as equal.

## Consequences

- It trains in about a second, and every answer can be explained.
- Irony and long context are out of reach.

## Time to change

When the interval of the gain of a larger model stays above zero; see [0007](0007-optional-language-model.md).

## Sources

- Pang and Lee (2005). [Seeing stars](https://aclanthology.org/P05-1015/).
- Cohen (1968). [Weighted kappa](https://doi.org/10.1037/h0026256).
