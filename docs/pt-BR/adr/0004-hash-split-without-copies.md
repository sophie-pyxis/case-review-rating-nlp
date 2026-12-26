[English](../../adr/0004-hash-split-without-copies.md) | **Português**

# 0004: Dividir por hash e remover textos copiados

**Situação:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 dividia por produto com um sorteio. Duas falhas ficaram escondidas:

1. Todos os textos de teste também estavam no treino, palavra por palavra, porque os dados tinham só 160 textos diferentes.
2. Quando chegavam produtos novos, o sorteio mudava e produtos antigos de teste iam para o treino.

## Decisão

- Um hash SHA-256 do número do produto decide o lado. O produto fica do mesmo lado para sempre.
- Um texto que aparece no teste sai do treino. Ele sai do treino, e não do teste, para que o teste mantenha a mistura natural.
- Os textos são comparados depois da limpeza, como o modelo os vê.

## Opções recusadas

- Guardar uma lista de produtos de teste: mais um arquivo para proteger e atualizar.
- CRC32: é rápido, mas linear. Com dois sais, um para o teste e outro para escolher configurações, as duas divisões andavam juntas. Um teste encontrou isso.
- Remover textos quase iguais: útil contra spam real, mas exige um limite que não sabemos justificar com estes dados.

## Consequências

- Com as frases da versão 1 não sobra nenhum dado de treino, e o programa avisa.
- A parcela de avaliações de teste é de cerca de um quarto, e não exatamente um quarto.

## Hora de mudar

Quando campanhas copiarem textos com pequenas mudanças, compare os textos por semelhança.

## Fonte

Kaufman, Rosset, Perlich e Stitelman (2012). [Leakage in data mining](https://doi.org/10.1145/2382577.2382579).
