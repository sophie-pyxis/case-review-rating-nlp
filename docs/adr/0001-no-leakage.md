# 0001: Use the text and nothing else

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

`recommends` is answered together with the rating. Gender, birth year and state are personal and add a fairness risk.

## Decision

Pass only the text to the model and test that the other fields are not used.

## Options refused

- Use every column: a better score that disappears in production.

## Consequences

- An honest score.
- If a business reason for another field appears, it needs its own review.

## Sources

- Kaufman, S., Rosset, S., Perlich, C. and Stitelman, O. (2012). Leakage in data mining: formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4). [Link](https://doi.org/10.1145/2382577.2382579)
