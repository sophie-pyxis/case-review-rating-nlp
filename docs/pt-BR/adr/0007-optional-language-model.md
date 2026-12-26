[English](../../adr/0007-optional-language-model.md) | **Português**

# 0007: Manter o modelo de linguagem opcional

**Situação:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Um codificador de frases multilíngue roda em um notebook. Medimos o `paraphrase-multilingual-MiniLM-L12-v2` na forma de 8 bits: licença Apache-2.0, dois arquivos, 128 MB. O codificador fica congelado, e os mesmos quatro cortes são aprendidos por cima, então só a leitura muda.

| Nas mesmas 964 avaliações reais | Modelo de palavras | Modelo de linguagem |
|---|---|---|
| Erro médio | 0,648 | 0,634 |
| Tempo mediano por texto | 0,033 ms | 3,211 ms |
| Memória máxima | 87 MB | 753 MB |

O ganho é de 0,015 estrela, com intervalo de -0,037 a 0,062. Treinado só com texto sintético, o modelo de linguagem vai pior que o de palavras em texto real: 1,303 contra 1,096.

## Decisão

Manter o modelo de palavras no caminho normal. Deixar o modelo de linguagem atrás de um adaptador com um só método, `encode()`, em um ambiente separado, com o próprio arquivo de versões. O download exige um comando explícito e confere um SHA-256.

## Opções recusadas

- Torná-lo padrão: a primeira execução baixaria 128 MB por um ganho que não está provado.
- Vetores estáticos de palavras para muitas línguas: os arquivos oficiais que encontramos têm cerca de 512 MB.
- Um modelo hospedado: os textos dos clientes sairiam do computador, e o resultado não poderia ser repetido.
- Fine-tuning: pode muito bem ganhar, como a dissertação abaixo relata para uma tarefa próxima. Exige uma máquina de treino e mais memória do que este caso promete.

## Consequências

- Quem usa Python 3.15 ainda não consegue rodar esta parte: em 26 de dezembro de 2026, o runtime tinha pacotes para Python 3.11 a 3.14.
- O tempo foi medido em um só computador, com uma thread.

## Hora de mudar

Quando o intervalo do ganho ficar acima de zero nos seus textos, e um ponto de kappa valer a memória.

## Fontes

- Reimers e Gurevych (2020). [Making monolingual sentence embeddings multilingual](https://aclanthology.org/2020.emnlp-main.365/).
- Souza (2022), dissertação de mestrado, UFRJ. Veja as [fontes](../references.md).
