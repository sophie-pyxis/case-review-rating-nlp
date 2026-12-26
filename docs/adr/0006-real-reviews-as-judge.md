**English** | [Português](../pt-BR/adr/0006-real-reviews-as-judge.md)

# 0006: Judge on real reviews

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 was measured only on synthetic sentences. We built a richer generator with eight levels: grammar, mixed opinions, negation, irony, typing mistakes, readers who disagree, and new words. Kappa fell from 1.00 to 0.80. Even the hardest level was far too kind: on real reviews the same model reaches 0.48.

## Decision

- Keep the generator. It shows which difficulty costs how much, and it can be shared without limits.
- Judge every model on a sample of a public corpus, B2W-Reviews01: 4,017 reviews of 1,873 products.
- Copy only the text, the stars, the answer to "do you recommend it?" and a new product number.
- Keep the data in its own folder with its own licence, CC BY-NC-SA 4.0. The weights in the page come from synthetic text only, so the page does not carry that licence.

## Options refused

- Synthetic data only: the score is a statement about our generator.
- The whole corpus: 49 MB in Git, with fields about people.
- Download the corpus at run time: the tests would need the network and an archived address.

## Consequences

- 200 real labels do better than 4,000 synthetic reviews: 0.118 stars less miss, interval 0.039 to 0.204.
- Anybody with a commercial use must delete `data/public`.
- The filter for personal data uses patterns. It can miss a name.

## Time to change

When you have reviews of your own. Two hundred labels are enough to start.

## Source

Real, Oshiro and Mafra (2019). [B2W-Reviews01: an open product reviews corpus](https://github.com/americanas-tech/b2w-reviews01).
