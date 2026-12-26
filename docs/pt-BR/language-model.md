[English](../language-model.md) | **Português**

# O modelo de linguagem opcional

O caminho normal nunca precisa desta página. Ela é para quem quer repetir a comparação.

| Fato | Valor |
|---|---|
| Modelo | [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), arquivo ONNX de 8 bits |
| Licença | Apache-2.0 |
| Download | Dois arquivos, 128 MB, revisão fixa, SHA-256 conferido |
| Python | 3.12, 3.13 ou 3.14. Em 26 de dezembro de 2026, o `onnxruntime` não tinha pacote para 3.15 |
| Medido em | Apple M4, macOS, Python 3.12.14, 26 de dezembro de 2026, uma thread |

## Instalar e medir

```sh
python3.12 -m venv .venv-lm
.venv-lm/bin/python -m pip install --require-hashes -r requirements-lm.lock
.venv-lm/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv-lm/bin/python -m review_rating.language_model var/minilm     # baixa 128 MB
.venv-lm/bin/python -m review_rating.measure var/minilm            # escreve docs/measured.json
```

No Windows, o Python do ambiente é `.venv-lm\Scripts\python`. Não executamos esta página em Windows nem em Linux.

## Como a comparação é feita

- O codificador fica congelado. Ele transforma cada texto em 384 números.
- O mesmo treino do modelo de palavras aprende uma força por número e os quatro cortes.
- A penalidade e o limite são escolhidos em produtos de treino separados, como no modelo de palavras.
- O tempo é medido em um processo novo, um texto depois do outro.

## Outro modelo

Escreva uma classe com um método, `encode(batch)`, que devolva uma linha de números por texto, e passe-a para `VectorModel.fit`. O teste `test_any_encoder_fits_the_adapter` mostra o menor exemplo.
