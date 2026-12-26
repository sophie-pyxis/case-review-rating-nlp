[English](../../adr/0003-simple-model-first.md) | **Português**

# 0003: Começar com um modelo simples

**Situação:** aceita; a forma do modelo foi substituída pela [0005](0005-ordered-stars.md) | **Arquiteta:** Sophie Pyxis

## Contexto

Modelos de linguagem grandes fazem esta tarefa, a um custo maior. Sem um modelo simples, ninguém sabe dizer o que esse custo compra.

## Decisão

Usar palavras e pares de palavras. Manter palavras comuns como "não", para que "não recomendo" sobreviva. Medir o erro médio em estrelas e o kappa quadrático, que pune um erro de quatro estrelas dezesseis vezes mais que um erro de uma.

Comparar com a melhor constante. A versão 1 usava a nota mais comum, cinco estrelas, com erro de 1,498. A nota do meio, quatro estrelas, erra 1,247 nos mesmos dados, então o ganho estava exagerado.

## Opções recusadas

- Começar com um modelo grande: não há referência para julgar o ganho.
- Acurácia como medida: ela trata todos os erros como iguais.

## Consequências

- Treina em cerca de um segundo, e toda resposta pode ser explicada.
- Ironia e contexto longo ficam fora do alcance.

## Hora de mudar

Quando o intervalo do ganho de um modelo maior ficar acima de zero; veja a [0007](0007-optional-language-model.md).

## Fontes

- Pang e Lee (2005). [Seeing stars](https://aclanthology.org/P05-1015/).
- Cohen (1968). [Weighted kappa](https://doi.org/10.1037/h0026256).
