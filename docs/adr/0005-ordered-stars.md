**English** | [Português](../pt-BR/adr/0005-ordered-stars.md)

# 0005: One score and four cuts

**Status:** accepted, supersedes the form of the model in [0003](0003-simple-model-first.md) | **Architect:** Sophie Pyxis

## Context

Version 1 treated the five ratings as five unrelated classes. Each word had five weights, and nobody could say in one sentence what a word does. Nothing told the model that four is closer to five than to one.

## Decision

Give each word one push. Add the pushes to one score. Cut the line of scores into five parts with four learned cuts. This is the proportional odds model of McCullagh (1980).

The answer is the middle star of the five chances, because the middle has the smallest average miss.

## Options refused

- Five classes: checked once during the review, on the same real split, with a miss of 0.647 against 0.648 now. The score is the same. The reason for the change is the explanation, not the score.
- Linear regression: simple, but it gives no chance for each star, so it cannot express doubt.
- A ready-made package for ordered models: one more dependency for about sixty lines that a reader can follow.

## Consequences

- The explanation is the sum itself. No second method has to guess it.
- The model is one small JSON file, 0.16 MB, and the page runs it in the browser. A test compares both.
- One push per word is a strong assumption. A word cannot say "either one star or five".

## Time to change

When a group of texts, such as mixed reviews, needs two peaks in its chances.

## Sources

- McCullagh (1980). [Regression models for ordinal data](https://doi.org/10.1111/j.2517-6161.1980.tb01109.x).
- Pang and Lee (2005). [Seeing stars](https://aclanthology.org/P05-1015/).
