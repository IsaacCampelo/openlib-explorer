"""
Aba 2 — Explorador de Autores (Authors API).
Responsável: Pedro Ryan
"""
from __future__ import annotations

from collections import Counter
import re
from typing import Optional

import streamlit as st

from src.api_client import OpenLibraryClient
from src.charts import grafico_barras_ranking, grafico_rosca_proporcao
from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    OpenLibraryError,
    ResourceNotFoundError,
)
from src.models import Autor
from src.processing import contar_assuntos_autor

# Chaves de st.session_state (CHAVE_AUTOR é compartilhada com a Aba 1)
CHAVE_AUTOR = "author_key"
CHAVE_CANDIDATOS = "autor_candidatos"

MODOS_BUSCA = ("Nome do autor", "Chave (ID)")
PADRAO_CHAVE_AUTOR = re.compile(r"^(?:/authors/)?(OL\d+A)$", re.IGNORECASE)
LIMITE_PADRAO_OBRAS = 50
LIMITE_MAXIMO_OBRAS = 200

def _extrair_chave_valida(texto: str) -> Optional[str]:
    """Reconhece uma chave de autor da Open Library (ex.: OL23919A ou /authors/OL23919A)."""
    correspondencia = PADRAO_CHAVE_AUTOR.match(texto.strip())
    if correspondencia:
        return correspondencia.group(1).upper()
    return None


@st.cache_data(show_spinner="Carregando dados do autor...", ttl=3600)
def _buscar_autor_cacheado(
    _client: OpenLibraryClient, author_key: str, limite_obras: int
) -> Autor:
    """Consulta a Authors API com cache para evitar requisições repetidas."""
    return _client.buscar_autor_por_chave(author_key, limite_obras=limite_obras)


@st.cache_data(show_spinner="Procurando autores correspondentes...", ttl=3600)
def _buscar_candidatos_por_nome(
    _client: OpenLibraryClient, nome: str
) -> list[tuple[str, str]]:
    """Usa a Search API para descobrir chaves de autores a partir de um nome.

    Retorna uma lista ordenada por relevância de tuplas (chave, nome).
    """
    livros = _client.buscar_livros(nome, campo="author", limite=20)
    frequencia: Counter[str] = Counter()
    nomes_por_chave: dict[str, str] = {}

    for livro in livros:
        for nome_autor, chave in zip(livro.autores, livro.chaves_autores):
            frequencia[chave] += 1
            nomes_por_chave.setdefault(chave, nome_autor)

    chaves_ordenadas = sorted(
        nomes_por_chave,
        key=lambda chave: (-frequencia[chave], nomes_por_chave[chave].lower()),
    )
    return [(chave, nomes_por_chave[chave]) for chave in chaves_ordenadas]


def _carregar_autor(
    client: OpenLibraryClient, author_key: str, limite_obras: int
) -> Optional[Autor]:
    """Executa a busca do autor e traduz exceções do domínio em mensagens na tela."""
    try:
        return _buscar_autor_cacheado(client, author_key, limite_obras)
    except ResourceNotFoundError as erro:
        st.error(f"Autor não encontrado: {erro.message}")
    except EmptyResultsError as erro:
        st.warning(erro.message)
    except APIConnectionError as erro:
        st.error(f"Não foi possível consultar a Open Library. {erro.message}")
    except OpenLibraryError as erro:
        st.error(erro.message)
    return None


def _processar_busca_direta(
    client: OpenLibraryClient, termo: str, modo: str
) -> None:
    """Processa o envio do formulário da Aba 2 (por nome ou por chave direta)."""
    termo_limpo = termo.strip()

    if not termo_limpo:
        st.warning("Informe o nome do autor ou uma chave Open Library (ex.: OL34184A).")
        return

    chave_detectada = _extrair_chave_valida(termo_limpo)
    if modo == "Chave (ID)" or chave_detectada is not None:
        chave_final = chave_detectada or termo_limpo.removeprefix("/authors/").strip("/")
        st.session_state[CHAVE_AUTOR] = chave_final
        st.session_state.pop(CHAVE_CANDIDATOS, None)
        st.session_state.pop("seletor_candidatos_autor", None)
        return

    try:
        candidatos = _buscar_candidatos_por_nome(client, termo_limpo)
    except EmptyResultsError as erro:
        st.warning(erro.message)
        return
    except APIConnectionError as erro:
        st.error(f"Não foi possível consultar a Open Library. {erro.message}")
        return
    except OpenLibraryError as erro:
        st.error(erro.message)
        return

    if not candidatos:
        st.warning(
            f"Nenhum autor com identificador disponível foi encontrado para '{termo_limpo}'."
        )
        return

    st.session_state[CHAVE_CANDIDATOS] = candidatos
    st.session_state[CHAVE_AUTOR] = candidatos[0][0]
    st.session_state.pop("seletor_candidatos_autor", None)

def _renderizar_seletor_candidatos(chave_atual: str) -> str:
    """Se a busca por nome retornou mais de um autor, permite alternar entre eles."""
    candidatos: list[tuple[str, str]] = st.session_state.get(CHAVE_CANDIDATOS, [])
    chaves = [chave for chave, _ in candidatos]

    if len(candidatos) <= 1 or chave_atual not in chaves:
        return chave_atual

    nomes = dict(candidatos)
    contagem = Counter(nomes.values())

    def _rotulo(chave: str) -> str:
        nome = nomes[chave]
        return f"{nome} ({chave})" if contagem[nome] > 1 else nome

    escolhida = st.selectbox(
        "Outros autores encontrados na busca por nome",
        chaves,
        index=chaves.index(chave_atual),
        format_func=_rotulo,
        key="seletor_candidatos_autor",
    )
    if escolhida != chave_atual:
        st.session_state[CHAVE_AUTOR] = escolhida
    return escolhida


def _renderizar_ficha_autor(autor: Autor) -> None:
    """Exibe os dados biográficos e metadados principais do autor."""
    nome = autor.nome or "Não informado"
    nascimento = autor.data_nascimento or "Não informado"
    falecimento = autor.data_falecimento or "Não informado"
    biografia = autor.biografia or "Biografia indisponível."

    with st.container(border=True):
        st.markdown(f"### {nome}")
        col_id, col_nasc, col_falec = st.columns(3)
        col_id.markdown(
            f"**ID Open Library:** [`{autor.chave}`](https://openlibrary.org/authors/{autor.chave})"
        )
        col_nasc.markdown(f"**Nascimento:** {nascimento}")
        col_falec.markdown(f"**Falecimento:** {falecimento}")
        st.markdown("**Biografia**")
        st.write(biografia)


def _renderizar_metricas(autor: Autor) -> None:
    """Exibe os indicadores numéricos (KPIs) do autor e das obras carregadas."""
    obras_carregadas = len(autor.obras)
    assuntos_unicos = len(autor.assuntos_unicos())
    obras_com_assunto = sum(1 for obra in autor.obras if obra.get("assuntos"))
    pct_catalogadas = (
        f"{(obras_com_assunto / obras_carregadas) * 100:.1f}%"
        if obras_carregadas > 0
        else "N/D"
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de obras no acervo", autor.total_obras)
    col2.metric("Obras carregadas", obras_carregadas)
    col3.metric("Assuntos distintos", assuntos_unicos)
    col4.metric("Com assuntos catalogados", pct_catalogadas)


def _renderizar_graficos(autor: Autor) -> None:
    """Renderiza o ranking de assuntos (barras) e a proporção de obras catalogadas (rosca)."""
    col_barras, col_rosca = st.columns([3, 2])

    with col_barras:
        df_assuntos = contar_assuntos_autor(autor, n=10)
        if not df_assuntos.empty:
            st.plotly_chart(
                grafico_barras_ranking(
                    df_assuntos,
                    "quantidade",
                    "assunto",
                    "Top 10 assuntos do autor",
                )
            )
        else:
            st.info(
                "As obras carregadas deste autor não possuem assuntos catalogados "
                "para gerar o ranking."
            )

    with col_rosca:
        if autor.obras:
            com_assuntos = sum(1 for obra in autor.obras if obra.get("assuntos"))
            sem_assuntos = len(autor.obras) - com_assuntos
            st.plotly_chart(
                grafico_rosca_proporcao(
                    ["Com assuntos catalogados", "Sem assuntos catalogados"],
                    [com_assuntos, sem_assuntos],
                    "Obras com assuntos catalogados",
                )
            )
        else:
            st.info("Nenhuma obra carregada para calcular a proporção.")


def _renderizar_tabela_obras(autor: Autor) -> None:
    """Exibe a lista bibliográfica do autor com filtro rápido por título ou assunto."""
    st.markdown("#### Obras carregadas")

    if not autor.obras:
        st.info("Nenhuma obra foi retornada para este autor.")
        return

    filtro = st.text_input(
        "Filtrar obras por título ou assunto",
        placeholder="Digite parte do título ou um tema...",
        key=f"filtro_obras_{autor.chave}",
    ).strip().lower()

    linhas = []
    for obra in autor.obras:
        titulo = str(obra.get("titulo") or "Título indisponível")
        assuntos = obra.get("assuntos") or []
        assuntos_texto = ", ".join(assuntos) if assuntos else "Não informado"

        if filtro and filtro not in titulo.lower() and filtro not in assuntos_texto.lower():
            continue

        resumo_assuntos = (
            ", ".join(assuntos[:6]) + ("..." if len(assuntos) > 6 else "")
            if assuntos
            else "Não informado"
        )
        linhas.append(
            {
                "Título": titulo,
                "Qtd. assuntos": len(assuntos),
                "Assuntos": resumo_assuntos,
            }
        )

    st.caption(f"Exibindo {len(linhas)} de {len(autor.obras)} obras carregadas.")
    if not linhas:
        st.warning("Nenhuma obra corresponde ao filtro digitado.")
        return

    st.dataframe(linhas, hide_index=True)


def render(client: OpenLibraryClient) -> None:
    st.subheader("Explorador de Autores")

    with st.form("form_busca_autor"):
        col_termo, col_modo = st.columns([3, 1.5])
        termo = col_termo.text_input(
            "Autor (nome ou chave Open Library):",
            placeholder="Ex.: Machado de Assis ou OL34184A",
        )
        modo = col_modo.selectbox("Buscar por", list(MODOS_BUSCA))
        enviado = st.form_submit_button("Explorar autor")

    if enviado:
        _processar_busca_direta(client, termo, modo)

    chave_atual = st.session_state.get(CHAVE_AUTOR)
    if not chave_atual:
        st.info(
            "Selecione um autor na aba “Pesquisa de Livros” ou busque pelo nome "
            "ou chave (ID) acima para começar."
        )
        return

    chave_atual = _renderizar_seletor_candidatos(chave_atual)

    chave_input = f"input_limite_obras_{chave_atual}"
    limite_solicitado = int(
        st.session_state.get(chave_input, LIMITE_PADRAO_OBRAS)
    )

    autor = _carregar_autor(client, chave_atual, limite_solicitado)
    if autor is None:
        return

    st.divider()
    _renderizar_ficha_autor(autor)

    if autor.total_obras > 1:
        max_permitido = min(autor.total_obras, LIMITE_MAXIMO_OBRAS)
        valor_inicial = min(limite_solicitado, max_permitido)
        passo = 5 if max_permitido >= 10 else 1

        col_limite, _ = st.columns([1.8, 4.2])
        col_limite.number_input(
            f"Obras a carregar (máx. {max_permitido})",
            min_value=1,
            max_value=max_permitido,
            value=valor_inicial,
            step=passo,
            disabled=max_permitido == 1,
            key=chave_input,
            help=(
                f"Este autor possui {autor.total_obras} obra(s) no acervo "
                f"(limite máximo por consulta: {LIMITE_MAXIMO_OBRAS})."
            ),
        )

    _renderizar_metricas(autor)
    _renderizar_graficos(autor)
    _renderizar_tabela_obras(autor)