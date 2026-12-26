**English** | [Português](pt-BR/language-model.md)

# The optional language model

The normal path never needs this page. It is for readers who want to repeat the comparison.

| Fact | Value |
|---|---|
| Model | [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), 8-bit ONNX file |
| Licence | Apache-2.0 |
| Download | Two files, 128 MB, fixed revision, SHA-256 checked |
| Python | 3.12, 3.13 or 3.14. On 26 December 2026 `onnxruntime` had no package for 3.15 |
| Measured on | Apple M4, macOS, Python 3.12.14, 26 December 2026, one thread |

## Install and measure

```sh
python3.12 -m venv .venv-lm
.venv-lm/bin/python -m pip install --require-hashes -r requirements-lm.lock
.venv-lm/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv-lm/bin/python -m review_rating.language_model var/minilm     # downloads 128 MB
.venv-lm/bin/python -m review_rating.measure var/minilm            # writes docs/measured.json
```

On Windows the Python of the environment is `.venv-lm\Scripts\python`. We did not run this page on Windows or Linux.

## How it is compared

- The encoder is frozen. It turns each text into 384 numbers.
- The same training as for the word model learns one push per number and the four cuts.
- Penalty and limit are chosen on held training products, as for the word model.
- Time is measured in a fresh process, one text after the other.

## Another model

Write a class with one method, `encode(batch)`, that returns one row of numbers per text, and pass it to `VectorModel.fit`. `test_any_encoder_fits_the_adapter` shows the smallest example.
