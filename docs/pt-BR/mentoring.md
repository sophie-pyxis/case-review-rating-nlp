[English](../mentoring.md) | **Português**

# Guia de mentoria: estrelas a partir do texto da avaliação

Leia o README primeiro. Responda sozinho e depois compare. Cada pergunta diz o que uma boa resposta contém.

## Engenheiro sênior

1. **A divisão por produto estava correta, e a nota de 0,955 ainda assim não valia nada. Por quê?**
   Uma boa resposta encontra os textos copiados, mede (160 textos diferentes, 100% vistos no treino) e propõe uma verificação que rode a cada push.
2. **Qual constante é a referência honesta quando a medida é o erro médio?**
   A nota do meio, e não a mais comum. Uma boa resposta calcula as duas: 1,247 e 1,498 nos dados da versão 1.
3. **"Não superou as expectativas" recebe cinco estrelas. Explique com as forças das palavras.**
   As palavras "superou", "as expectativas" e os pares empurram para cima, e um único "não" é fraco demais. Uma boa resposta também diz por que mais pares de palavras não resolvem o caso geral.
4. **Como testar que nenhum outro campo chega ao modelo?**
   Altere os campos e compare as respostas. Procurar nomes no código-fonte não é um teste.

## Engenheiro principal

1. **O modelo de linguagem tem uma nota melhor na tabela. Você troca o modelo de palavras?**
   Olhe o intervalo pareado: 0,015 estrela, de -0,037 a 0,062. Depois o preço: cerca de 100 vezes o tempo e 9 vezes a memória. Uma boa resposta diz qual tamanho de teste resolveria a questão.
2. **Como você montaria um teste confiável com 300 rótulos?**
   Só produtos novos, dois leitores para uma parte dos textos, um intervalo por produtos e nenhuma configuração escolhida no teste.
3. **A regra da dúvida funciona na média. Onde ela falha?**
   Onde o modelo erra com certeza, como na ironia, e onde as chances não são honestas, como depois de uma troca de loja. Uma boa resposta acrescenta uma amostra aleatória de textos respondidos para pessoas conferirem.
4. **Por que o CRC32 foi uma escolha ruim para duas divisões?**
   Ele é linear: dois prefixos mudam o resultado por um valor fixo, então uma divisão depende da outra.
5. **O que registrar em produção, e por quanto tempo?**
   Parcela de palavras conhecidas, parcela respondida, estrelas dadas e versão do modelo. O texto não, a menos que haja um motivo, um prazo e um responsável.

## Arquiteto principal

1. **Uma diretora quer dados sintéticos no lugar da rotulagem, porque é mais barato. O que você responde?**
   Mostre o que cada um compra: 4.000 avaliações sintéticas erram 1,10 estrela; 200 rótulos reais, 0,98; 1.000 rótulos, 0,74. Diga para que os dados sintéticos ainda servem: descobrir qual dificuldade pesa e testar o pipeline.
2. **Quem é dono do significado de "três estrelas"?**
   Uma pessoa do negócio, com uma instrução escrita e com versão. Quando dois leitores discordam, o teto do modelo é a concordância entre eles.
3. **O corpus público proíbe uso comercial. O que isso muda?**
   Pasta e licença separadas, nenhum peso vindo dele no produto e um plano para rótulos próprios. Uma boa resposta consulta um advogado sobre os limites, em vez de adivinhar.
4. **Quando parar de melhorar o modelo?**
   Quando uma nota errada custar menos que a próxima melhoria. Uma boa resposta tem o custo de uma nota errada, ou diz como descobri-lo.

## O que cada nível precisa mostrar

| Nível | Espere |
|---|---|
| Engenheiro sênior | Uma solução correta, os testes e as formas como ela falha |
| Engenheiro principal | A opção recusada, o que quebra com dez vezes o volume e o custo |
| Arquiteto principal | Quem é dono da decisão, quando revê-la e o que ela pede de outros times |

## A mesma ideia em outros repositórios

Leia as duas decisões lado a lado. A ideia é a mesma, e os motivos não.

| Ideia | Aqui | Lá |
|---|---|---|
| A dúvida vai para uma pessoa | [0008](adr/0008-abstain-when-in-doubt.md) | [ADR Hub: a pessoa decide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/adr/0013-the-person-decides.md) |
| Um resultado melhor não basta para adotar um modelo | [0007](adr/0007-optional-language-model.md) | [Escalações de LoL: sem efeito de pares](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/pt-BR/adr/0007-no-pair-effects.md) |
| Dizer o que dados inventados conseguem provar | [0006](adr/0006-real-reviews-as-judge.md) | [Escalações de LoL: só partidas simuladas](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/pt-BR/adr/0008-simulated-matches-only.md) |

**Compare.** Aqui uma pessoa recebe os textos em dúvida; no ADR Hub ela recebe no máximo cinco perguntas por vez. Como você escolheria esse limite para este caso?

Que nível cada decisão teria na sua empresa, e quem aprovaria? O [guia de decisão](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/decision-guide.md) do ADR Hub ajuda a responder.

O curso gratuito [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/pt/#casos) mostra as aulas que usam este repositório.
