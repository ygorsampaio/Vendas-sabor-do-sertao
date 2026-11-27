# Painel de Vendas — Sabor do Sertão

Painel interativo em Streamlit para análise de vendas da rede fictícia de
lanchonetes **Sabor do Sertão**, com lojas em Recife, Olinda, Caruaru,
Petrolina e Garanhuns.

## Como rodar localmente

```bash
pip install -r requirements.txt
python gerar_dados.py
streamlit run app.py
```

Depois, no painel que abrir no navegador, envie o arquivo
`vendas_sabor_do_sertao.csv` gerado no passo anterior pelo campo de upload na
barra lateral.

## O que o painel faz

1. **Exploração dos dados** — primeiras linhas, resumo estatístico e
   tratamento de valores ausentes na coluna `avaliacao`.
2. **Indicadores (KPIs)** — faturamento total, número de vendas, ticket médio
   e avaliação média.
3. **Filtros** — por cidade, categoria e intervalo de datas, na barra lateral.
   Todos os KPIs e gráficos reagem aos filtros.
4. **Gráficos** — faturamento mensal, faturamento por cidade, top 5 produtos
   mais vendidos, participação por forma de pagamento e mapa de calor de
   vendas por dia da semana/hora.
5. **Insights e exportação** — três conclusões automáticas geradas a partir
   dos dados filtrados e botão para baixar o CSV filtrado.
6. **Explorador livre (bônus)** — aba que aceita qualquer CSV e permite
   escolher eixo X, eixo Y e tipo de gráfico.

## Print do painel funcionando

> Substitua esta linha por um print de tela do seu painel rodando, como
> pedido no enunciado (`st.screenshot` do navegador ou ferramenta de captura
> do seu sistema operacional).

![Painel funcionando](print_painel.png)

## Publicação (opcional)

Para publicar no [Streamlit Community Cloud](https://streamlit.io/cloud):

1. Suba este repositório no GitHub.
2. Crie uma conta/login no Streamlit Community Cloud com o GitHub.
3. Aponte para o repositório e o arquivo `app.py`.
4. Link do app publicado: `<cole aqui o link após publicar>`
