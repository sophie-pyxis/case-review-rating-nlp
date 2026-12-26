[English](../../adr/0008-abstain-when-in-doubt.md) | **Português**

# 0008: Deixar os textos em dúvida para uma pessoa

**Situação:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 dava nota a todo texto, até a um texto vazio. Uma nota errada custa mais que nenhuma nota quando dispara uma ação, como encerrar uma reclamação.

## Decisão

O modelo só responde quando as duas condições valem:

1. Ele conhece pelo menos uma palavra do texto.
2. O erro que ele mesmo espera está abaixo de um limite. O limite é escolhido em produtos de treino e mantém cerca de 80% dos textos deles.

Todo o resto vai para uma pessoa, e as estrelas que ela dá viram um rótulo novo.

## Opções recusadas

- Um limite sobre a maior chance: com cinco estrelas ordenadas, 40% para quatro e 40% para cinco não é uma dúvida que importe.
- Um limite fixo: ele significaria outra coisa depois de cada treino.

## Consequências

- Em avaliações reais, o modelo responde 74,6% dos textos com erro de 0,505. Os textos deixados têm erro de 1,069.
- A regra confia nas chances do modelo. Treinado com texto sintético, ele promete demais, com distância de 0,198 contra 0,041. Ali a regra é mais fraca.
- A regra não encontra textos em que o modelo erra com certeza, como a ironia. Experimente no simulador.
- A parcela que vai para pessoas é uma escolha do negócio. Ela decide de quantas pessoas você precisa.

## Hora de mudar

Quando a parcela de textos respondidos ficar abaixo de 70% por uma semana, o vocabulário mudou: rotule cerca de 200 textos e treine de novo.

## Fontes

- Chow (1970). [On optimum recognition error and reject tradeoff](https://doi.org/10.1109/TIT.1970.1054406).
- Guo, Pleiss, Sun e Weinberger (2017). [On calibration of modern neural networks](https://proceedings.mlr.press/v70/guo17a.html).
