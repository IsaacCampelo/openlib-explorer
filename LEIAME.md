# OpenLib Explorer (AP3 - CK0442)

Aplicação analítica em **Python + Streamlit** para pesquisa, exploração e análise de dados bibliográficos usando as APIs públicas da **Open Library** (Search, Authors e Subjects).

## Estrutura do Projeto

```text
openlib-explorer/
├── app.py                  # Ponto de entrada Streamlit
├── requirements.txt        # Dependências do projeto
├── LEIAME.md               # Instruções de instalação, execução e testes
├── src/
│   ├── exceptions.py       # Exceções customizadas (Dev 1)
│   ├── models.py           # Classes de domínio (Dev 1)
│   ├── api_client.py       # Cliente das 3 APIs da Open Library (Dev 1)
│   ├── processing.py       # Limpeza, filtros e agregações funcionais (Dev 2)
│   ├── charts.py           # Geradores de gráficos Plotly (Dev 3)
│   └── ui/
│       ├── tab_livros.py   # Aba 1: Pesquisa de Livros (Dev 4)
│       ├── tab_autores.py  # Aba 2: Explorador de Autores (Dev 4)
│       └── tab_assuntos.py # Aba 3: Panorama por Assunto (Dev 3)
└── tests/
    ├── test_models.py      # Testes dos modelos (Dev 5)
    ├── test_api_client.py  # Testes do cliente API com mocks (Dev 5)
    └── test_processing.py  # Testes do processamento de dados (Dev 5)
```

## Como Instalar e Executar

### 1. Criar e ativar o ambiente virtual

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Executar a aplicação

```bash
streamlit run app.py
```

### 4. Executar os testes automatizados

```bash
pytest
```

## Equipe

- **Isaac (Backend / APIs & POO):** `src/exceptions.py`, `src/models.py`, `src/api_client.py`
- **Emanuelle (Dados & Prog. Funcional):** `src/processing.py`
- **João Victor (Visualização & Aba Assuntos):** `src/charts.py`, `src/ui/tab_assuntos.py`
- **Pedro Ryan (Frontend Streamlit - Core & Abas 1-2):** `app.py`, `src/ui/tab_livros.py`, `src/ui/tab_autores.py`
- **Thyego (QA, Testes & Documentação):** `tests/*`, `requirements.txt`, `LEIAME.md`
