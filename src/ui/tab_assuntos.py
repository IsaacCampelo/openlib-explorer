"""
Aba 3 — Panorama por Assunto (Subjects API).
Responsável: Dev 3
"""

from __future__ import annotations

import streamlit as st

from src.api_client import OpenLibraryClient
from src.charts import grafico_barras_ranking, grafico_dispersao_edicoes
from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    OpenLibraryError,
    ResourceNotFoundError,
)
from src.models import ResumoAssunto
from src.processing import (
    calcular_metricas_livros,
    contar_top_autores,
    livros_para_dataframe,
)


ASSUNTOS_SUGERIDOS = [
    "science_fiction",
    "history",
    "python",
    "fantasy",
    "data_science",
]

_COLUNAS_TABELA_ASSUNTO = ["Título", "Autores", "Ano", "Edições", "E-book"]


@st.cache_data(ttl=600, show_spinner=False)
def _buscar_assunto_cacheado(
    _client: OpenLibraryClient,
    assunto: str,
    limite: int = 50,
) -> ResumoAssunto:
    """Consulta a Subjects API com cache para evitar chamadas repetidas."""
    return _client.buscar_por_assunto(assunto, limite=limite)


def _formatar_inteiro(valor: int) -> str:
    """Formata inteiros no padrão brasileiro com ponto como separador de milhar."""
    return f"{valor:,}".replace(",", ".")


def _formatar_nome_assunto(slug: str) -> str:
    """Converte identificadores com underline em rótulos legíveis."""
    return slug.replace("_", " ").title()


def render(client: OpenLibraryClient) -> None:
    st.subheader("Panorama por Assunto")
    st.caption(
        "Analise o acervo de um tema na Open Library: volume total, relação entre ano e "
        "edições, autores mais frequentes e tabela resumo das obras."
    )

    col_sugerido, col_custom, col_limite = st.columns([2, 2, 1])

    with col_sugerido:
        assunto_sugerido = st.selectbox(
            "Escolha um assunto sugerido:",
            options=ASSUNTOS_SUGERIDOS,
            format_func=_formatar_nome_assunto,
            key="tab_assuntos_sugerido",
        )

    with col_custom:
        assunto_personalizado = st.text_input(
            "Ou digite outro assunto (em inglês):",
            placeholder="Ex.: machine learning, philosophy, brazil",
            key="tab_assuntos_personalizado",
        )

    with col_limite:
        limite = st.slider(
            "Amostra:",
            min_value=20,
            max_value=100,
            value=50,
            step=10,
            key="tab_assuntos_limite",
        )

    assunto_escolhido = (
        assunto_personalizado.strip()
        if assunto_personalizado and assunto_personalizado.strip()
        else assunto_sugerido
    )

    try:
        with st.spinner(f"Consultando acervo para '{assunto_escolhido}'..."):
            resumo = _buscar_assunto_cacheado(client, assunto_escolhido, limite=limite)
    except EmptyResultsError as erro:
        st.warning(f"Nenhum resultado encontrado: {erro}")
        return
    except ResourceNotFoundError as erro:
        st.warning(f"Assunto não encontrado na Open Library: {erro}")
        return
    except APIConnectionError as erro:
        st.error(f"Erro de conexão com a Open Library: {erro}")
        return
    except OpenLibraryError as erro:
        st.error(f"Não foi possível consultar o assunto: {erro}")
        return

    st.markdown(f"#### Assunto analisado: **{_formatar_nome_assunto(resumo.assunto)}**")

    metricas = calcular_metricas_livros(resumo.livros)

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total no Acervo", _formatar_inteiro(resumo.total_acervo))
    kpi2.metric("Amostra Analisada", _formatar_inteiro(resumo.total_amostra()))
    kpi3.metric("Média de Edições", f"{metricas['media_edicoes']:.1f}")
    kpi4.metric("Obras com E-book", f"{metricas['percentual_ebooks']:.1f}%")

    df_livros = livros_para_dataframe(resumo.livros)
    df_top_autores = contar_top_autores(resumo.livros, n=10)

    col_dispersao, col_ranking = st.columns(2)

    with col_dispersao:
        fig_dispersao = grafico_dispersao_edicoes(df_livros)
        st.plotly_chart(fig_dispersao, use_container_width=True)

    with col_ranking:
        fig_autores = grafico_barras_ranking(
            df_top_autores,
            x_col="quantidade",
            y_col="autor",
            titulo="Top 10 Autores no Assunto",
        )
        st.plotly_chart(fig_autores, use_container_width=True)

    st.markdown("#### Obras Mais Editadas na Amostra")
    if df_livros.empty:
        st.info("Nenhuma obra disponível para exibir na tabela resumo.")
        return

    colunas_exibicao = [c for c in _COLUNAS_TABELA_ASSUNTO if c in df_livros.columns]
    df_tabela = (
        df_livros[colunas_exibicao]
        .sort_values(by="Edições", ascending=False, na_position="last")
        .reset_index(drop=True)
    )
    st.dataframe(df_tabela, use_container_width=True, hide_index=True)
