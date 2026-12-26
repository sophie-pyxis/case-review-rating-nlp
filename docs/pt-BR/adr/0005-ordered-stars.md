[English](../../adr/0005-ordered-stars.md) | **Português**

# 0005: Uma pontuação e quatro cortes

**Situação:** aceita, substitui a forma do modelo da [0003](0003-simple-model-first.md) | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 tratava as cinco notas como cinco classes sem relação. Cada palavra tinha cinco pesos, e ninguém conseguia dizer em uma frase o que uma palavra faz. Nada avisava o modelo de que quatro está mais perto de cinco que de um.

## Decisão

Dar a cada palavra uma única força. Somar as forças em uma pontuação. Cortar a linha das pontuações em cinco partes, com quatro cortes aprendidos. É o modelo de chances proporcionais de McCullagh (1980).

A resposta é a estrela do meio das cinco chances, porque o meio tem o menor erro médio.

## Opções recusadas

- Cinco classes: verificado uma vez durante a revisão, na mesma divisão real, com erro de 0,647 contra 0,648 agora. A nota é a mesma. O motivo da troca é a explicação, e não a nota.
- Regressão linear: simples, mas não dá a chance de cada estrela, então não sabe expressar dúvida.
- Um pacote pronto para modelos ordinais: mais uma dependência, no lugar de umas sessenta linhas que se conseguem ler.

## Consequências

- A explicação é a própria soma. Nenhum segundo método precisa adivinhá-la.
- O modelo é um arquivo JSON pequeno, de 0,16 MB, e a página o executa no navegador. Um teste compara os dois.
- Uma só força por palavra é uma suposição forte. Uma palavra não consegue dizer "uma estrela ou cinco".

## Hora de mudar

Quando um grupo de textos, como o das opiniões mistas, precisar de dois picos nas chances.

## Fontes

- McCullagh (1980). [Regression models for ordinal data](https://doi.org/10.1111/j.2517-6161.1980.tb01109.x).
- Pang e Lee (2005). [Seeing stars](https://aclanthology.org/P05-1015/).
