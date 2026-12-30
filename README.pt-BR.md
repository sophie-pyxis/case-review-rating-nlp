[English](README.md) | **Português**

![Lanternas de papel sobem de uma feira noturna até cinco constelações, de uma a cinco estrelas](docs/img/pt/hero.svg)

# Estrelas a partir do texto da avaliação

Prever uma nota de 1 a 5 a partir de uma avaliação em português, com um teste honesto. **[Abra a página interativa](https://sophie-pyxis.github.io/case-review-rating-nlp/pt/)** e tente enganar o modelo.

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/case-review-rating-nlp/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/case-review-rating-nlp/)
[![Testes](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-review-rating-nlp/ci.yml?branch=main&style=for-the-badge&label=testes&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-review-rating-nlp/actions/workflows/ci.yml)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Estudo de caso para mentoria.** Inspirado em desafios de contratação que já fiz e em processos que já conduzi, no setor de tecnologia jurídica. Reescrito do zero com dados sintéticos e públicos, sem vínculo com nenhuma empresa. Tenho mais de 12 anos em dados, incluindo pesquisa, e já liderei e contratei times de dados.

> **Por que este repositório foi refeito.** Ele substitui uma versão anterior minha. Em 2026, refiz a arquitetura, o código, os testes e a documentação com os padrões que aprendi na prática e que hoje ensino em mentorias. O resultado é um case para estudar, apresentar e discutir.

## O problema em um minuto

Quantas estrelas o cliente deu, se só lermos o texto? O modelo é a parte fácil. A parte difícil é um teste em que se possa acreditar.

A primeira versão deste caso chegou a um kappa de 0,955. Kappa é a concordância acima do acaso; 1 é perfeito. A nota não valia nada: os dados tinham só 160 textos diferentes, e **todo texto de teste já tinha sido lido no treino**. Dividir por produto não resolvia, porque as mesmas frases estavam dos dois lados.

Esta versão recomeça a partir desse erro:

- **Texto sintético diz pouco sobre texto real.** O mesmo modelo cai de um kappa de 0,80 em avaliações sintéticas para 0,48 em reais.
- **Rótulos reais valem mais que inventados.** 200 rótulos reais vencem 4.000 avaliações sintéticas.
- **Um modelo maior não provou o seu preço.** Um modelo de linguagem local poupa 0,015 estrela por avaliação, com um intervalo que contém o zero, e demora cerca de 100 vezes mais.
- **Um modelo precisa poder ficar calado.** Os textos que ele deixa para uma pessoa têm o dobro do erro dos outros.

![A concordância do mesmo modelo cai quando o texto sintético fica realista](docs/img/pt/ladder.svg)

## Como rodar

Você precisa de Python 3.12 ou mais novo. Sem conta, sem chave, sem Docker. A primeira execução baixa os pacotes travados.

```sh
make up                      # três textos avaliados e a página em http://127.0.0.1:8160
python3 tasks.py up          # o mesmo sem make; no Windows: python tasks.py up
```

| Tarefa | O que faz |
|---|---|
| `python3 tasks.py rate "não gostei"` | Dá nota a um texto e mostra os motivos |
| `python3 tasks.py test` | Todos os testes, com a rede bloqueada |
| `python3 tasks.py demo` | Todos os experimentos, cerca de 30 segundos; escreve `docs/results.json` |
| `python3 tasks.py docs` | Desenha as figuras e as duas páginas a partir dos resultados |
| `python3 tasks.py measure` | Tempo e memória no seu computador |
| `python3 tasks.py lint` | Estilo, tipos e uma explicação para cada linha |

O modelo de linguagem é opcional: [como instalar e medir](docs/pt-BR/language-model.md).

## Resultados

Todas as linhas usam as mesmas 964 avaliações reais, de 455 produtos que nenhum modelo viu. O erro é a distância média em estrelas (MAE); menor é melhor. Os intervalos sorteiam produtos inteiros 1.000 vezes.

| Modelo | Texto do treino | Erro médio em estrelas (intervalo de 95%) | Kappa (intervalo de 95%) | ms por texto |
|---|---|---|---|---|
| Constante, sempre 4 estrelas | real | 1,324 (1,230 – 1,425) | 0,000 (0,000 – 0,000) | 0,004 |
| Modelo de palavras | sintético | 1,096 (1,034 – 1,159) | 0,480 (0,428 – 0,527) | 0,033 |
| Modelo de linguagem (opcional) | sintético | 1,303 (1,235 – 1,372) | 0,344 (0,296 – 0,390) | 3,211 |
| Modelo de palavras | real | 0,648 (0,600 – 0,701) | 0,781 (0,751 – 0,810) | 0,033 |
| Modelo de linguagem (opcional) | real | 0,634 (0,592 – 0,676) | 0,798 (0,773 – 0,821) | 3,211 |

Não está provado que o modelo de linguagem com treino real seja melhor: comparado nos mesmos textos, o ganho é de 0,015 estrela, com intervalo de -0,037 a 0,062.

**Três formas de testar o modelo de palavras** (kappa). A divisão aleatória e o campo proibido favorecem o modelo. Nos dados reais, a divisão aleatória não acrescenta quase nada, porque a maioria dos produtos tem uma ou duas avaliações.

| Teste | Sintético | Real |
|---|---|---|
| Honesto: divisão por produto | 0,803 (0,785 – 0,827) | 0,781 (0,751 – 0,810) |
| Divisão aleatória | 0,884 (0,870 – 0,896) | 0,791 (0,766 – 0,816) |
| Com o campo “recommends” (recomenda) | 0,904 (0,894 – 0,918) | 0,852 (0,831 – 0,872) |

**A regra da dúvida.** O modelo responde quando conhece pelo menos uma palavra e espera um erro pequeno. O limite é escolhido em produtos de treino, para manter cerca de 80% dos textos.

| Treino → teste | Respondida | Erro, respondidos | Erro, deixados |
|---|---|---|---|
| sintético → sintético | 71,7% | 0,422 | 0,962 |
| sintético → real | 54,7% | 0,882 | 1,355 |
| real → real | 74,6% | 0,505 | 1,069 |

**Custo de uma resposta** em um Apple M4 com Python 3.12, 26 de dezembro de 2026. Outras máquinas dão outros números.

| Modelo | ms, mediana | ms, 5% mais lentos | Memória máxima, MB | Arquivos, MB |
|---|---|---|---|---|
| Constante | 0,004 | 0,005 | 86 | 0 |
| Modelo de palavras | 0,033 | 0,079 | 87 | 0,16 |
| Modelo de linguagem | 3,211 | 10,273 | 753 | 127,5 |

![200 rótulos reais vencem 4.000 avaliações sintéticas](docs/img/pt/labels.svg)

## Decisões

| Registro | Decisão | Motivo |
|---|---|---|
| [0001](docs/pt-BR/adr/0001-no-leakage.md) | Usar só o texto, nada mais | Os outros campos sabem a resposta ou são pessoais |
| [0002](docs/pt-BR/adr/0002-split-by-product.md) | Dividir por produto | A pergunta é como o modelo se sai em produtos novos |
| [0003](docs/pt-BR/adr/0003-simple-model-first.md) | Começar com um modelo simples | Ele define a barra para modelos maiores |
| [0004](docs/pt-BR/adr/0004-hash-split-without-copies.md) | Dividir por hash e remover textos copiados | As mesmas frases estavam dos dois lados |
| [0005](docs/pt-BR/adr/0005-ordered-stars.md) | Uma pontuação e quatro cortes | As estrelas têm ordem, e a soma se explica sozinha |
| [0006](docs/pt-BR/adr/0006-real-reviews-as-judge.md) | Julgar com avaliações reais | Uma nota sintética diz pouco sobre texto real |
| [0007](docs/pt-BR/adr/0007-optional-language-model.md) | Manter o modelo de linguagem opcional | O ganho dele não está provado |
| [0008](docs/pt-BR/adr/0008-abstain-when-in-doubt.md) | Deixar os textos em dúvida para uma pessoa | Eles têm o dobro do erro |

## Limites

- As avaliações reais vêm de uma loja brasileira em 2018. Outra loja ou outro ano pode dar outros números.
- O gerador só tem nove frases irônicas, então a ironia parece mais fácil nos dados sintéticos do que é.
- A parcela de leitores que discordam (30%) é uma suposição. O corpus real tem um leitor por avaliação.
- O modelo de palavras soma palavras. Ele não percebe ironia nem muitas negações, e pode errar com certeza.
- O modelo de linguagem foi medido em um único Mac, com Python 3.12. Em 26 de dezembro de 2026, o runtime dele não tinha pacote para Python 3.15.
- Os dados pessoais foram retirados da amostra real com padrões de texto. Um padrão não é uma prova.

## Leia o código nesta ordem

| Arquivo | O que você aprende |
|---|---|
| [records.py](src/review_rating/records.py) | A única porta entre os dados e um modelo |
| [words.py](src/review_rating/words.py) | Como um texto vira palavras e pares |
| [split.py](src/review_rating/split.py) | Uma divisão que não muda quando chegam dados |
| [models.py](src/review_rating/models.py) | A constante, e uma pontuação com quatro cortes |
| [metrics.py](src/review_rating/metrics.py) | Erro, kappa, intervalos, chances honestas e dúvida |
| [generator.py](src/review_rating/generator.py) | Texto sintético em oito níveis de realismo |
| [study.py](src/review_rating/study.py) | Todos os experimentos e todos os números |
| [language_model.py](src/review_rating/language_model.py) | O adaptador para um modelo de linguagem local |

O código e os comentários estão em inglês; a página mostra cada explicação também em português. Documentos: [arquitetura](docs/pt-BR/architecture.md), [guia de mentoria](docs/pt-BR/mentoring.md) (com as mesmas ideias em outros repositórios), [fontes](docs/pt-BR/references.md), [modelo de linguagem](docs/pt-BR/language-model.md).

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/pt/hero.svg" width="100%" alt="Três cartas iguais voam até um mostrador aceso e sai um único selo"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md">API de escore de crédito</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/lol-win-prediction/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/lol-win-prediction/main/docs/img/pt/hero.svg" width="100%" alt="Duas constelações espelhadas de cinco sigilos abstratos se encaram sobre um rio luminoso"></a><br><b><a href="https://github.com/sophie-pyxis/lol-win-prediction/blob/main/README.pt-BR.md">Previsão de vitória pelas escalações do LoL</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/sopa-ontology-graph/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/sopa-ontology-graph/main/docs/img/pt/hero.svg" width="100%" alt="À noite, à beira de um porto, papéis caem numa panela acesa de sopa de letrinhas, e o vapor vira uma constelação de fatos ligados"></a><br><b><a href="https://github.com/sophie-pyxis/sopa-ontology-graph/blob/main/README.pt-BR.md">SOPA Ontology Graph</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença e créditos

O código é [MIT](LICENSE). Escrito por Sophie Pyxis. **A pasta `data/public` tem outra licença:** é uma amostra do B2W-Reviews01, da B2W Digital, sob CC BY-NC-SA 4.0, só para uso não comercial. O [README](data/public/README.md) da pasta dá o crédito e lista as mudanças.
