[English](../../adr/0006-real-reviews-as-judge.md) | **Português**

# 0006: Julgar com avaliações reais

**Situação:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 só foi medida em frases sintéticas. Construímos um gerador mais rico, com oito níveis: gramática, opiniões mistas, negação, ironia, erros de digitação, leitores que discordam e palavras novas. O kappa caiu de 1,00 para 0,80. Mesmo o nível mais difícil era gentil demais: em avaliações reais, o mesmo modelo chega a 0,48.

## Decisão

- Manter o gerador. Ele mostra quanto custa cada dificuldade e pode ser compartilhado sem limites.
- Julgar todos os modelos em uma amostra de um corpus público, o B2W-Reviews01: 4.017 avaliações de 1.873 produtos.
- Copiar só o texto, as estrelas, a resposta a "você recomenda?" e um número novo de produto.
- Guardar os dados em uma pasta própria, com licença própria, CC BY-NC-SA 4.0. Os pesos da página vêm só de texto sintético, então a página não carrega essa licença.

## Opções recusadas

- Só dados sintéticos: a nota vira uma afirmação sobre o nosso gerador.
- O corpus inteiro: 49 MB no Git, com campos sobre pessoas.
- Baixar o corpus durante a execução: os testes precisariam da rede e de um endereço arquivado.

## Consequências

- 200 rótulos reais vão melhor que 4.000 avaliações sintéticas: 0,118 estrela a menos de erro, intervalo de 0,039 a 0,204.
- Quem tiver uso comercial precisa apagar `data/public`.
- O filtro de dados pessoais usa padrões. Um nome pode escapar.

## Hora de mudar

Quando você tiver as suas próprias avaliações. Duzentos rótulos bastam para começar.

## Fonte

Real, Oshiro e Mafra (2019). [B2W-Reviews01: an open product reviews corpus](https://github.com/americanas-tech/b2w-reviews01).
