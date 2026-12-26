[English](../../adr/0001-no-leakage.md) | **Português**

# 0001: Usar só o texto, nada mais

**Situação:** aceita, proteção trocada na versão 2 | **Arquiteta:** Sophie Pyxis

## Contexto

O cliente responde "você recomenda?" no mesmo momento em que dá as estrelas. Essa resposta não existe quando o texto não tem estrelas, então um modelo que a usa funciona no teste e falha em produção. Gênero, ano de nascimento e estado são dados pessoais e trazem risco de injustiça.

## Decisão

`texts()`, em `records.py`, é o único caminho entre os dados e um modelo, e devolve só textos. Os campos pessoais nem estão na nossa cópia dos dados.

A versão 1 tinha um teste para essa regra, mas ele procurava nomes de campos no código-fonte. Um modelo que usasse todas as colunas de uma vez passava. O teste novo altera todos os outros campos e confere que nenhuma resposta muda.

## Opções recusadas

- Usar todas as colunas: o kappa sobe de 0,781 para 0,852 em avaliações reais, e o ganho some em produção.
- Manter uma lista de nomes proibidos: a lista só protege contra os nomes de que alguém se lembrou.

## Consequências

- Uma nota honesta.
- Uma entrada nova exige uma função nova, e isso aparece na revisão.

## Hora de mudar

Quando um campo for conhecido antes de a avaliação ser escrita e o negócio tiver um motivo para usá-lo.

## Fonte

Kaufman, Rosset, Perlich e Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
