import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sabor do Sertão", layout="wide")
st.title("Painel de Vendas: Sabor do Sertão")


@st.cache_data
def carregar(arquivo):
    return pd.read_csv(arquivo, parse_dates=["data"])


arquivo = st.sidebar.file_uploader("Envie o CSV de vendas", type="csv")
if arquivo is None:
    st.info("Envie o arquivo para começar.")
    st.stop()

df = carregar(arquivo)

# ----------------------------------------------------------------------
# Nível 1: Exploração
# ----------------------------------------------------------------------
st.header("1. Exploração dos dados")

st.subheader("Primeiras linhas")
st.dataframe(df.head())

st.subheader("Resumo estatístico")
st.dataframe(df.describe())

st.subheader("Valores ausentes por coluna")
ausentes = df.isna().sum()
st.dataframe(ausentes[ausentes > 0].rename("qtd_ausentes"))

mediana_avaliacao = df["avaliacao"].median()
df["avaliacao"] = df["avaliacao"].fillna(mediana_avaliacao)
st.caption(
    f"Os valores ausentes de 'avaliacao' foram preenchidos com a mediana "
    f"({mediana_avaliacao:.1f}), em vez da média, porque a mediana é mais "
    f"robusta a notas extremas (ex.: avaliações 1 ou 5 isoladas) e preserva "
    f"melhor a distribuição original das notas (que são valores inteiros de 1 a 5)."
)

# ----------------------------------------------------------------------
# Nível 3: Filtros (definidos antes dos KPIs/gráficos para que todos reajam)
# ----------------------------------------------------------------------
st.sidebar.header("Filtros")

cidades_sel = st.sidebar.multiselect(
    "Cidade", options=sorted(df["cidade"].unique()), default=sorted(df["cidade"].unique())
)
categorias_sel = st.sidebar.multiselect(
    "Categoria", options=sorted(df["categoria"].unique()), default=sorted(df["categoria"].unique())
)
data_min, data_max = df["data"].min().date(), df["data"].max().date()
intervalo_datas = st.sidebar.date_input(
    "Intervalo de datas", value=(data_min, data_max), min_value=data_min, max_value=data_max
)

if isinstance(intervalo_datas, tuple) and len(intervalo_datas) == 2:
    data_ini, data_fim = intervalo_datas
else:
    data_ini, data_fim = data_min, data_max

df_filtrado = df[
    df["cidade"].isin(cidades_sel)
    & df["categoria"].isin(categorias_sel)
    & (df["data"].dt.date >= data_ini)
    & (df["data"].dt.date <= data_fim)
]

if df_filtrado.empty:
    st.warning("Nenhum dado para os filtros selecionados.")
    st.stop()

# ----------------------------------------------------------------------
# Nível 2: Indicadores (KPIs)
# ----------------------------------------------------------------------
st.header("2. Indicadores (KPIs)")

faturamento_total = df_filtrado["total"].sum()
numero_vendas = len(df_filtrado)
ticket_medio = df_filtrado["total"].mean()
avaliacao_media = df_filtrado["avaliacao"].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Faturamento total", f"R$ {faturamento_total:,.2f}")
col2.metric("Número de vendas", f"{numero_vendas:,}")
col3.metric("Ticket médio", f"R$ {ticket_medio:,.2f}")
col4.metric("Avaliação média", f"{avaliacao_media:.2f} ⭐")

# ----------------------------------------------------------------------
# Nível 4: Gráficos
# ----------------------------------------------------------------------
st.header("3. Gráficos")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Faturamento mensal", "Faturamento por cidade", "Top 5 produtos", "Formas de pagamento", "Mapa de calor"]
)

with tab1:
    fat_mensal = (
        df_filtrado.groupby(df_filtrado["data"].dt.to_period("M"))["total"]
        .sum()
        .reset_index()
    )
    fat_mensal["data"] = fat_mensal["data"].astype(str)
    fig1 = px.line(
        fat_mensal, x="data", y="total", markers=True,
        title="Faturamento mensal", labels={"data": "Mês", "total": "Faturamento (R$)"},
    )
    st.plotly_chart(fig1, use_container_width=True)

with tab2:
    fat_cidade = df_filtrado.groupby("cidade")["total"].sum().reset_index().sort_values("total", ascending=False)
    fig2 = px.bar(
        fat_cidade, x="cidade", y="total", title="Faturamento por cidade",
        labels={"cidade": "Cidade", "total": "Faturamento (R$)"},
    )
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    top5 = (
        df_filtrado.groupby("produto")["quantidade"].sum().reset_index()
        .sort_values("quantidade", ascending=False).head(5)
    )
    fig3 = px.bar(
        top5.sort_values("quantidade"), x="quantidade", y="produto", orientation="h",
        title="Top 5 produtos mais vendidos (quantidade)",
        labels={"quantidade": "Quantidade vendida", "produto": "Produto"},
    )
    st.plotly_chart(fig3, use_container_width=True)

with tab4:
    pagamento = df_filtrado["pagamento"].value_counts().reset_index()
    pagamento.columns = ["pagamento", "quantidade"]
    fig4 = px.pie(
        pagamento, names="pagamento", values="quantidade",
        title="Participação de cada forma de pagamento",
    )
    st.plotly_chart(fig4, use_container_width=True)

with tab5:
    df_filtrado = df_filtrado.copy()
    df_filtrado["dia_semana"] = df_filtrado["data"].dt.day_name()
    ordem_dias = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat = (
        df_filtrado.groupby(["dia_semana", "hora"])["total"].sum()
        .reset_index()
    )
    fig5 = px.density_heatmap(
        heat, x="hora", y="dia_semana", z="total", histfunc="sum",
        category_orders={"dia_semana": ordem_dias},
        title="Faturamento por dia da semana e hora",
        labels={"hora": "Hora do dia", "dia_semana": "Dia da semana", "total": "Faturamento (R$)"},
    )
    st.plotly_chart(fig5, use_container_width=True)

# ----------------------------------------------------------------------
# Nível 5: Insights e exportação
# ----------------------------------------------------------------------
st.header("4. Insights")

cidade_top = fat_cidade.iloc[0]["cidade"]
produto_top = top5.iloc[-1]["produto"]
pagamento_top = pagamento.sort_values("quantidade", ascending=False).iloc[0]["pagamento"]

st.markdown(
    f"""
- **{cidade_top}** é a cidade com maior faturamento no período filtrado, o que sugere
  priorizar reposição de estoque e equipe nessa unidade.
- **{produto_top}** é o produto mais vendido em quantidade, podendo justificar
  combos ou promoções cruzadas para aumentar o ticket médio.
- **{pagamento_top}** é a forma de pagamento preferida dos clientes, reforçando a
  importância de manter essa opção sempre disponível e sem instabilidades.
"""
)

csv_exportado = df_filtrado.to_csv(index=False).encode("utf-8")
st.download_button(
    "Baixar CSV filtrado", data=csv_exportado, file_name="vendas_filtradas.csv", mime="text/csv"
)

# ----------------------------------------------------------------------
# Desafio bônus: Explorador livre
# ----------------------------------------------------------------------
st.header("5. Explorador livre (bônus)")

arquivo_livre = st.file_uploader("Envie qualquer CSV para explorar", type="csv", key="explorador")
if arquivo_livre is not None:
    df_livre = pd.read_csv(arquivo_livre)
    colunas = df_livre.columns.tolist()

    col_x = st.selectbox("Eixo X", options=colunas, key="eixo_x")
    col_y = st.selectbox("Eixo Y", options=colunas, key="eixo_y")
    tipo_grafico = st.selectbox(
        "Tipo de gráfico", options=["Dispersão", "Linha", "Barras"], key="tipo_grafico"
    )

    if tipo_grafico == "Dispersão":
        fig_livre = px.scatter(df_livre, x=col_x, y=col_y, title=f"{col_y} vs {col_x}")
    elif tipo_grafico == "Linha":
        fig_livre = px.line(df_livre, x=col_x, y=col_y, title=f"{col_y} ao longo de {col_x}")
    else:
        fig_livre = px.bar(df_livre, x=col_x, y=col_y, title=f"{col_y} por {col_x}")

    st.plotly_chart(fig_livre, use_container_width=True)
else:
    st.caption("Envie um CSV acima para montar gráficos livres.")
