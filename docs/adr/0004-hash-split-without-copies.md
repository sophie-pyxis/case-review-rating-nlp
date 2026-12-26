**English** | [Português](../pt-BR/adr/0004-hash-split-without-copies.md)

# 0004: Split by a hash and remove copied texts

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 split by product with a random draw. Two faults stayed hidden:

1. All test texts were also in the training, word for word, because the data had only 160 different texts.
2. When new products arrived, the draw changed and old test products moved to the training.

## Decision

- A SHA-256 hash of the product number decides the side. A product keeps its side for ever.
- A text that appears in the test is removed from the training. It is removed there, and not from the test, so the test keeps its natural mix.
- Texts are compared after cleaning, as the model sees them.

## Options refused

- Keep a stored list of test products: one more file to protect and to update.
- CRC32: it is fast, but linear. With two salts, one for the test and one for choosing settings, the two splits moved together. A test found it.
- Remove only texts that are nearly equal: useful for real spam, but it needs a threshold that we cannot justify with this data.

## Consequences

- With the sentences of version 1 there is no training data left, and the program says so.
- The share of test reviews is about one quarter, not exactly one quarter.

## Time to change

When campaigns copy texts with small changes, compare texts by similarity.

## Source

Kaufman, Rosset, Perlich and Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
