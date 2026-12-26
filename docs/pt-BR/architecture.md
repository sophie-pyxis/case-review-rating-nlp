[English](../architecture.md) | **Português**

# Arquitetura: estrelas a partir do texto da avaliação

## Quem lê o quê

Organizado como sugere a ISO/IEC/IEEE 42010: um leitor, uma preocupação e a visão que responde a ela.

| Leitor | Preocupação | Visão |
|---|---|---|
| Dono do produto | É útil? O que precisa de nós? | [Rótulos reais](#o-que-precisamos-pagar) |
| Cientista de dados | A nota é honesta? | [Divisão](#a-nota-é-honesta), [calibração](#o-modelo-conhece-os-próprios-limites) |
| Engenheiro | De onde vem cada número? | [Contêineres](#as-partes) |
| Responsável por privacidade | Quais dados de pessoas são usados? | [Registro](#o-que-chega-ao-modelo) |
| Operação | O que acontece quando os clientes usam palavras novas? | [Estados](#falha-e-recuperação) |
| Arquiteto principal | Quando pagar por um modelo maior? | [Decisão](#quando-usar-um-modelo-maior) |

## O sistema visto de fora

![Tudo roda em um computador; dois downloads são opcionais](../img/pt/context.svg)

## As partes

![Um só estudo escreve os números; figuras, página e README apenas leem](../img/pt/containers.svg)

As regras (`records`, `words`, `split`, `models`, `metrics`) não conhecem arquivo, rede nem relógio. O estudo e a página dependem delas, nunca o contrário. Um banco de dados ou um framework web não acrescentaria nada aqui, então não há nenhum: todo o estado é um arquivo CSV e dois arquivos JSON.

## O que chega ao modelo

![Só o texto passa pela porta até o modelo](../img/pt/record.svg)

## A nota é honesta?

![Antes, todos os textos de teste tinham sido lidos no treino; agora, nenhum](../img/pt/split.svg)

## O que precisamos pagar?

![200 rótulos reais vencem 4.000 avaliações sintéticas](../img/pt/labels.svg)

## Uma resposta, passo a passo

![As chamadas por trás de uma nota](../img/pt/rating.svg)

## O modelo conhece os próprios limites?

![Treinado com texto sintético, o modelo promete demais](../img/pt/calibration.svg)

![Erro médio em nove grupos de avaliações reais](../img/pt/groups.svg)

## Falha e recuperação

![Palavras novas levam a uma pessoa, a pessoa dá rótulos e o modelo é treinado de novo](../img/pt/drift.svg)

A parcela de palavras conhecidas não precisa de rótulos, então é o primeiro sinal. Ela foi de 90% no treino real com texto real e de 55% no treino sintético com texto real.

## Quando usar um modelo maior

![Três perguntas antes de pagar por um modelo maior](../img/pt/larger.svg)

## Atributos de qualidade

Nomes da ISO/IEC 25010. Um atributo sem evidência é um desejo.

| Atributo | Como o desenho garante | Evidência |
|---|---|---|
| Correção funcional | A melhor constante como barra, intervalo por produtos | `test_the_word_model_beats_the_constant`, `test_measures_equal_scikit_learn` |
| Teste honesto | Nenhum produto e nenhum texto em comum | `test_no_test_text_was_seen_in_training`, `test_the_public_split_shares_nothing` |
| Confidencialidade | Uma porta que só devolve texto; nenhum campo pessoal na amostra | `test_other_fields_cannot_change_an_answer`, `test_the_public_sample_has_no_personal_fields` |
| Explicabilidade | A soma é a explicação | `test_the_pushes_are_the_whole_answer` |
| Confiabilidade | O modelo pode se recusar a responder | `test_a_text_without_known_words_gets_no_answer`, `test_the_doubt_finds_the_harder_texts` |
| Repetibilidade | Sementes fixas, divisão por hash, pacotes travados | `test_the_published_result_can_be_repeated`, `test_a_product_keeps_its_side_when_data_arrives` |
| Desempenho | 0,033 ms por texto e 0,16 MB em um Apple M4 | `docs/measured.json` |
| Isolamento | Nenhuma biblioteca de nuvem; os testes não saem do computador | `test_the_network_is_refused`, `test_the_normal_path_loads_no_cloud_and_no_language_model` |
| Portabilidade | A página e o Python dão a mesma resposta | `test_the_simulator_rates_like_python` |

## O que muda com dez vezes o volume

- O treino lê os textos duas vezes e mantém uma tabela esparsa na memória. 40.000 avaliações cabem em um notebook; não medimos mais de 6.000.
- A divisão por hash dispensa lista, então não cresce.
- O vocabulário cresce. Aumente o número mínimo de textos por palavra antes de comprar memória.

## O que este caso não reproduz

- Um serviço: não há login, limite de requisições nem latência de rede.
- Moderação: insultos, spam e avaliações falsas não são detectados.
- O processo de rotulagem: como escrever a instrução e como medir dois leitores. O [artigo de onde vem a imagem da página](https://dev.to/sophie-pyxis/qualidade-quando-duas-pessoas-leem-os-mesmos-dados-e-chegam-a-decisoes-diferentes-32ep) trata disso.

Não há caminho para a nuvem, porque nada aqui precisa dela.

## Onde isso fica em um método corporativo

| Documento | Fase do TOGAF ADM |
|---|---|
| README, *O problema em um minuto* | A, Visão da Arquitetura |
| Visões acima | B, C e D, Negócio, Sistemas de Informação e Tecnologia |
| Registros de decisão | E, Oportunidades e Soluções |
| Testes e CI | G, Governança da Implementação |
| *Hora de mudar* em cada registro | H, Gestão de Mudanças da Arquitetura |
