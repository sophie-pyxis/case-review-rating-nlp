**English** | [Português](../pt-BR/adr/0007-optional-language-model.md)

# 0007: Keep the language model optional

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

A multilingual sentence encoder can run on a laptop. We measured `paraphrase-multilingual-MiniLM-L12-v2` in its 8-bit form: licence Apache-2.0, two files, 128 MB. The encoder stays frozen, and the same four cuts are learned on top, so only the reading differs.

| On the same 964 real reviews | Word model | Language model |
|---|---|---|
| Average miss | 0.648 | 0.634 |
| Median time per text | 0.033 ms | 3.211 ms |
| Peak memory | 87 MB | 753 MB |

The gain is 0.015 stars, with an interval from -0.037 to 0.062. Trained on synthetic text only, the language model does worse than the word model on real text: 1.303 against 1.096.

## Decision

Keep the word model in the normal path. Keep the language model behind an adapter with one method, `encode()`, in a separate environment with its own lock file. The download needs an explicit command and checks a SHA-256.

## Options refused

- Make it the default: the first run would download 128 MB for a gain that is not proved.
- Static word vectors for many languages: the official files that we found have about 512 MB.
- A hosted model: texts of customers would leave the computer, and the result could not be repeated.
- Fine-tuning: it may well win, as the dissertation below reports for a related task. It needs a training machine and more memory than this case promises.

## Consequences

- Python 3.15 readers cannot run this part yet: on 26 December 2026 the runtime had packages for Python 3.11 to 3.14.
- The time was measured on one computer, with one thread.

## Time to change

When the interval of the gain stays above zero on your texts, and one point of kappa is worth the memory.

## Sources

- Reimers and Gurevych (2020). [Making monolingual sentence embeddings multilingual](https://aclanthology.org/2020.emnlp-main.365/).
- Souza (2022), master's dissertation, UFRJ. See [sources](../references.md).
