# 0003: Start with a simple model

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Large language models can do this task, at a higher cost and with data leaving the company.

## Decision

Use words and word pairs, keep stop words so that *não recomendo* survives, and measure quadratic kappa, which punishes a miss by four stars more than a miss by one.

## Options refused

- Tuned transformer or LLM first: no reference to judge the gain.
- Accuracy as the metric: treats all misses as equal.

## Consequences

- Trains in seconds and can be explained.
- Sarcasm and long context are out of reach.

## Sources

- Pang, B. and Lee, L. (2005). Seeing stars: exploiting class relationships for sentiment categorization with respect to rating scales. *ACL 2005*. [Link](https://doi.org/10.3115/1219840.1219855)
- Cohen, J. (1968). Weighted kappa: nominal scale agreement with provision for scaled disagreement or partial credit. *Psychological Bulletin*, 70(4). [Link](https://doi.org/10.1037/h0026256)
- Souza, F., Nogueira, R. and Lotufo, R. (2020). BERTimbau: pretrained BERT models for Brazilian Portuguese. *BRACIS 2020*. [Link](https://doi.org/10.1007/978-3-030-61377-8_28)
