**English** | [Português](../pt-BR/adr/0001-no-leakage.md)

# 0001: Use the text and nothing else

**Status:** accepted, guard replaced in version 2 | **Architect:** Sophie Pyxis

## Context

The customer answers "do you recommend it?" at the same moment as the stars. The answer is not available when a text has no stars, so a model that uses it works in the test and fails in production. Gender, birth year and state are personal and add a fairness risk.

## Decision

`texts()` in `records.py` is the only way from the data to a model, and it returns strings. The personal fields are not even in our copy of the data.

Version 1 had a test for this rule, but it searched the source code for field names. A model that used every column at once passed it. The new test changes every other field and checks that no answer changes.

## Options refused

- Use every column: kappa rises from 0.781 to 0.852 on real reviews, and the gain disappears in production.
- Keep a list of forbidden names: a list protects only against names that somebody remembered.

## Consequences

- An honest score.
- A new input needs a new function, so it is seen in review.

## Time to change

A field is known before the review is written, and the business has a reason to use it.

## Source

Kaufman, Rosset, Perlich and Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
