[English](README.md) | **Português**

# Avaliações reais: uma amostra do B2W-Reviews01

**Licença desta pasta: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), e não MIT.** Você pode copiar, compartilhar e adaptar este arquivo para fins não comerciais, com crédito e sob a mesma licença. Para uso comercial, apague esta pasta: o gerador e os testes sintéticos continuam funcionando, e os comandos que precisam de texto real dizem o que falta.

**Crédito:** B2W Digital. Real, L., Oshiro, M. e Mafra, A. (2019). *B2W-Reviews01: an open product reviews corpus*. STIL 2019. Fonte oficial: <https://github.com/americanas-tech/b2w-reviews01>. O texto da licença no README de lá foi lido em 25 de dezembro de 2026.

**Arquivo:** `reviews.csv`, 4.017 avaliações de 1.873 produtos, com as colunas `product`, `stars`, `recommends` e `text`.

**O que mudou**

| Mudança | Motivo |
|---|---|
| Número, gênero, ano de nascimento e estado de quem avaliou, e a data, não foram copiados | Descrevem pessoas, e o modelo não pode usá-los |
| Os números de produto foram trocados; nomes, marcas e categorias não foram copiados | O estudo precisa de grupos, não de produtos |
| Textos com contatos, números longos, documentos ou palavras que anunciam um nome ficaram de fora | O corpus tem as palavras exatas dos clientes |
| Textos com mais de 600 caracteres ficaram de fora | Textos longos contam histórias pessoais com mais frequência |
| Produtos inteiros foram sorteados, com no máximo 30 avaliações cada | Um produto famoso não pode encher a amostra |

O filtro é um conjunto de padrões, não uma prova: um primeiro nome ainda pode estar em um texto. Se encontrar um, abra uma issue e a linha será removida.

**Para repetir:** baixe o CSV oficial e rode `python -I tools/sample_public_data.py caminho/para/B2W-Reviews01.csv`. O script confere o SHA-256 do arquivo antes.
