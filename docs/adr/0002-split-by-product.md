# 0002: Split by product

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

With a random split, the model can learn that one product is bad.

## Decision

Keep each product on one side only.

## Options refused

- Random split: optimistic.
- Split by date: better still when dates are reliable.

## Consequences

- A harder and fairer test.

## Sources

- Kaufman, S., Rosset, S., Perlich, C. and Stitelman, O. (2012). Leakage in data mining: formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4). [Link](https://doi.org/10.1145/2382577.2382579)
