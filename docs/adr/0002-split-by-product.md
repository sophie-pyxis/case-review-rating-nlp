**English** | [Português](../pt-BR/adr/0002-split-by-product.md)

# 0002: Split by product

**Status:** accepted, extended by [0004](0004-hash-split-without-copies.md) | **Architect:** Sophie Pyxis

## Context

Reviews of one product look alike. With a random split, the model can learn that one product is bad, or learn the words of a product that should be new.

## Decision

Keep each product on one side only.

## Options refused

- Random split: on synthetic reviews it lifts kappa from 0.803 to 0.884. On the real sample it adds only 0.010, inside the noise, because most products there have one or two reviews. We keep the rule, because nobody knows in advance which case applies.
- Split by date: better when dates are reliable. Our public sample has no dates, because they were removed with the personal data.

## Consequences

- A harder and fairer test.
- The intervals must also draw whole products, not rows.

## Time to change

When the question is about next month and not about new products, split by date.

## Source

Kaufman, Rosset, Perlich and Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
