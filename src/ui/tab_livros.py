"""
Aba 1 — Pesquisa de Livros (Search API).
Responsável: Pedro Ryan
"""
from __future__ import annotations

from collections import Counter
from typing import Optional

import streamlit as st

from src.api_client import OpenLibraryClient
from src.charts import grafico_linha_decadas
from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    OpenLibraryError,
    ResourceNotFoundError,
)
from src.models import Livro
from src.processing import (
    agrupar_por_decada,
    calcular_metricas_livros,
    filtrar_livros,
    livros_para_dataframe,
)

# Rótulo exibido ao usuário -> valor aceito por OpenLibraryClient.buscar_livros(campo=...)
CAMPOS_BUSCA = {"Qualquer campo": "q", "Título": "title", "Autor": "author"}

# Códigos ISO 639-2 mais comuns retornados pela Search API da Open Library
IDIOMAS_LEGIVEIS = {
    "afr": "Africâner",
    "alb": "Albanês",
    "ara": "Árabe",
    "arm": "Armênio",
    "aze": "Azerbaijano",
    "baq": "Basco",
    "bel": "Bielorrusso",
    "ben": "Bengali",
    "bos": "Bósnio",
    "bul": "Búlgaro",
    "cat": "Catalão",
    "chi": "Chinês",
    "cze": "Tcheco",
    "dan": "Dinamarquês",
    "dut": "Holandês",
    "eng": "Inglês",
    "epo": "Esperanto",
    "est": "Estoniano",
    "fao": "Feroês",
    "fin": "Finlandês",
    "fre": "Francês",
    "geo": "Georgiano",
    "ger": "Alemão",
    "gle": "Irlandês",
    "glg": "Galego",
    "gre": "Grego",
    "guj": "Guzerate",
    "heb": "Hebraico",
    "hin": "Hindi",
    "hrv": "Croata",
    "hun": "Húngaro",
    "ice": "Islandês",
    "ind": "Indonésio",
    "ita": "Italiano",
    "jpn": "Japonês",
    "kan": "Canarês",
    "kaz": "Cazaque",
    "khm": "Khmer",
    "kor": "Coreano",
    "lat": "Latim",
    "lav": "Letão",
    "lit": "Lituano",
    "mac": "Macedônio",
    "mal": "Malaiala",
    "mar": "Marata",
    "may": "Malaio",
    "mlt": "Maltês",
    "mon": "Mongol",
    "mul": "Múltiplos idiomas",
    "nep": "Nepalês",
    "nor": "Norueguês",
    "per": "Persa",
    "pol": "Polonês",
    "por": "Português",
    "rum": "Romeno",
    "rus": "Russo",
    "scc": "Sérvio",
    "scr": "Croata",
    "sin": "Cingalês",
    "slo": "Eslovaco",
    "slv": "Esloveno",
    "spa": "Espanhol",
    "srp": "Sérvio",
    "swe": "Sueco",
    "tam": "Tâmil",
    "tel": "Télugo",
    "tgl": "Tagalo",
    "tha": "Tailandês",
    "tur": "Turco",
    "ukr": "Ucraniano",
    "und": "Indeterminado",
    "urd": "Urdu",
    "vie": "Vietnamita",
    "wel": "Galês",
    "yid": "Iídiche",
}

# Chaves de st.session_state
CHAVE_BUSCA = "busca_livros"   # última busca enviada: (termo, campo)
CHAVE_AUTOR = "author_key"     # autor escolhido, lido pela Aba 2

TODOS_IDIOMAS = "Todos"


@st.cache_data(show_spinner="Consultando a Open Library...", ttl=3600)
def _buscar_livros_cacheado(
    _client: OpenLibraryClient, termo: str, campo: str, limite: int
) -> list[Livro]:
    """Busca com cache: mexer nos filtros não dispara nova requisição.

    O parâmetro `_client` começa com underscore para o Streamlit não tentar
    calcular o hash dele (objetos arbitrários não são hasheáveis).
    """
    return _client.buscar_livros(termo, campo=campo, limite=limite)


def _carregar_livros(
    client: OpenLibraryClient, termo: str, campo: str, limite: int
) -> Optional[list[Livro]]:
    """Executa a busca e traduz as exceções do domínio em avisos para o usuário."""
    try:
        return _buscar_livros_cacheado(client, termo, campo, limite)
    except EmptyResultsError as erro:
        st.warning(erro.message)
    except ResourceNotFoundError as erro:
        st.error(f"Recurso não encontrado: {erro.message}")
    except APIConnectionError as erro:
        st.error(f"Não foi possível consultar a Open Library. {erro.message}")
    except OpenLibraryError as erro:
        st.error(erro.message)
    return None


def _formatar_idioma(codigo: str) -> str:
    """Converte o código ISO 639-2 em nome legível, agrupando códigos raros."""
    if codigo == TODOS_IDIOMAS:
        return TODOS_IDIOMAS
    return IDIOMAS_LEGIVEIS.get(codigo, f"Outro ({codigo.upper()})")


def _renderizar_filtros(livros: list[Livro], chave_busca: str) -> dict:
    """Desenha os filtros dinâmicos e devolve os argumentos para filtrar_livros()."""
    anos = [l.ano_publicacao for l in livros if l.ano_publicacao is not None]
    idiomas = sorted(
        {idioma for l in livros for idioma in l.idiomas},
        key=lambda cod: _formatar_idioma(cod).lower(),
    )

    col_ano, col_idioma, col_ebook = st.columns(
        [3, 2, 2], vertical_alignment="bottom"
    )

    ano_min: Optional[int] = None
    ano_max: Optional[int] = None
    with col_ano:
        if anos and min(anos) < max(anos):
            limite_inf, limite_sup = min(anos), max(anos)
            faixa = st.slider(
                "Ano da primeira publicação",
                min_value=limite_inf,
                max_value=limite_sup,
                value=(limite_inf, limite_sup),
                key=f"filtro_ano_{chave_busca}_{limite_inf}_{limite_sup}",
            )
            # Só aplica o filtro se o usuário realmente estreitou a faixa;
            # assim livros sem ano não somem sem o usuário pedir.
            if faixa != (limite_inf, limite_sup):
                ano_min, ano_max = faixa
        elif anos:
            st.caption(f"Todos os livros com ano informado são de {anos[0]}.")
        else:
            st.caption("Nenhum resultado informa o ano de publicação.")

    with col_idioma:
        escolha = st.selectbox(
            "Idioma",
            [TODOS_IDIOMAS] + idiomas,
            format_func=_formatar_idioma,
            disabled=not idiomas,
            key=f"filtro_idioma_{chave_busca}",
        )
        idioma = None if escolha == TODOS_IDIOMAS else escolha

    with col_ebook:
        apenas_ebook = st.checkbox(
            "Apenas com e-book",
            key=f"filtro_ebook_{chave_busca}",
        )

    return {
        "ano_min": ano_min,
        "ano_max": ano_max,
        "idioma": idioma,
        "apenas_ebook": apenas_ebook,
    }


def _formatar_numero(
    valor: Optional[float],
    casas: int = 1,
    sufixo: str = "",
    zero_como_nd: bool = False,
) -> str:
    """Formata métricas numéricas tratando valores ausentes sem quebrar a tela."""
    if valor is None or (zero_como_nd and valor == 0):
        return "N/D"
    return f"{valor:.{casas}f}{sufixo}"


def _renderizar_metricas(livros: list[Livro]) -> None:
    metricas = calcular_metricas_livros(livros)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Livros", metricas.get("total", 0))
    col2.metric(
        "Média de edições",
        _formatar_numero(metricas.get("media_edicoes")),
    )
    col3.metric(
        "Média de páginas",
        _formatar_numero(metricas.get("media_paginas"), casas=0, zero_como_nd=True),
    )
    col4.metric(
        "Com e-book",
        _formatar_numero(metricas.get("percentual_ebooks"), sufixo="%"),
    )


def _renderizar_ponte_para_autores(livros: list[Livro]) -> None:
    """Permite escolher um autor dos resultados e enviá-lo para a Aba 2."""
    autores_por_chave: dict[str, str] = {}
    for livro in livros:
        for nome, chave in zip(livro.autores, livro.chaves_autores):
            autores_por_chave.setdefault(chave, nome)

    if not autores_por_chave:
        st.caption("Nenhum autor com identificador disponível nestes resultados.")
        return

    contagem_nomes = Counter(autores_por_chave.values())
    chaves_ordenadas = sorted(
        autores_por_chave,
        key=lambda chave: (autores_por_chave[chave].lower(), chave),
    )

    def _rotulo_autor(chave: str) -> str:
        nome = autores_por_chave[chave]
        if contagem_nomes[nome] > 1:
            return f"{nome} ({chave})"
        return nome

    st.markdown("#### Explorar um autor")
    col_select, col_botao = st.columns([3, 1], vertical_alignment="bottom")
    chave_escolhida = col_select.selectbox(
        "Autores encontrados",
        chaves_ordenadas,
        format_func=_rotulo_autor,
    )
    if col_botao.button("Explorar este autor", width="stretch"):
        st.session_state[CHAVE_AUTOR] = chave_escolhida
        st.session_state.pop("autor_candidatos", None)
        st.session_state.pop("seletor_candidatos_autor", None)
        st.success(
            f"Autor selecionado: {_rotulo_autor(chave_escolhida)}. "
            "Abra a aba “Explorador de Autores”."
        )


def _renderizar_resultados(livros: list[Livro], chave_busca: str) -> None:
    st.divider()
    filtros = _renderizar_filtros(livros, chave_busca)
    filtrados = filtrar_livros(livros, **filtros)
    st.caption(f"{len(filtrados)} de {len(livros)} livros após os filtros.")

    if not filtrados:
        st.warning("Nenhum livro corresponde aos filtros. Ajuste-os para ver resultados.")
        return

    _renderizar_metricas(filtrados)

    df_decadas = agrupar_por_decada(filtrados)
    if not df_decadas.empty:
        st.plotly_chart(grafico_linha_decadas(df_decadas))
    else:
        st.info("Os livros filtrados não possuem ano de publicação para gerar o gráfico por década.")

    st.dataframe(livros_para_dataframe(filtrados), hide_index=True)

    _renderizar_ponte_para_autores(filtrados)


def render(client: OpenLibraryClient) -> None:
    st.subheader("Pesquisa de Livros")

    with st.form("form_busca_livros"):
        col_termo, col_campo = st.columns([3, 1.5])
        termo = col_termo.text_input("Digite o título, autor ou assunto:")
        rotulo_campo = col_campo.selectbox("Buscar em", list(CAMPOS_BUSCA))
        enviado = st.form_submit_button("Pesquisar")

    col_limite, _ = st.columns([2, 4])
    limite = col_limite.slider(
        "Quantidade de resultados",
        20,
        100,
        50,
        step=10,
        key="slider_limite_livros",
    )

    if enviado:
        st.session_state[CHAVE_BUSCA] = (termo.strip(), CAMPOS_BUSCA[rotulo_campo])

    busca = st.session_state.get(CHAVE_BUSCA)
    if busca is None:
        st.info("Digite um termo e clique em Pesquisar para começar.")
        return

    termo_salvo, campo_salvo = busca[0], busca[1]
    livros = _carregar_livros(client, termo_salvo, campo_salvo, limite)
    if livros is None:
        return

    chave_busca = f"{termo_salvo}|{campo_salvo}|{limite}"
    _renderizar_resultados(livros, chave_busca)