[English](../../adr/0002-split-by-product.md) | **Português**

# 0002: Dividir por produto

**Situação:** aceita, ampliada pela [0004](0004-hash-split-without-copies.md) | **Arquiteta:** Sophie Pyxis

## Contexto

Avaliações do mesmo produto se parecem. Com uma divisão aleatória, o modelo pode aprender que um produto é ruim, ou aprender as palavras de um produto que deveria ser novo.

## Decisão

Manter cada produto em um lado só.

## Opções recusadas

- Divisão aleatória: em avaliações sintéticas, ela leva o kappa de 0,803 a 0,884. Na amostra real, acrescenta só 0,010, dentro do ruído, porque a maioria dos produtos tem uma ou duas avaliações. A regra fica, porque ninguém sabe de antemão qual é o caso.
- Divisão por data: melhor quando as datas são confiáveis. A nossa amostra pública não tem datas, porque elas saíram junto com os dados pessoais.

## Consequências

- Um teste mais difícil e mais justo.
- Os intervalos também precisam sortear produtos inteiros, e não linhas.

## Hora de mudar

Quando a pergunta for sobre o próximo mês, e não sobre produtos novos, divida por data.

## Fonte

Kaufman, Rosset, Perlich e Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
