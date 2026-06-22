# 📊 FinBot Pro — Assistente Virtual de Educação Financeira

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

O **FinBot Pro** é um **Agente de Inteligência Artificial Conversacional, RAG e Dashboard Web** completo focado em **Educação Financeira Pessoal**, construído para o desafio de projeto **"Construa Seu Assistente Virtual Com Inteligência Artificial"** da **DIO (Digital Innovation One)**, com base no repositório de exemplo do Tech Lead **Venilton FalvoJr** (`falvojr/dio-lab-bia-do-futuro`).

Esta versão avançada conta com **duas opções de interface** (Console CLI e Web Dashboard Interativo), possui **Memória Conversacional** (diálogo multi-turnos com a API do Google Gemini), **Busca Semântica Híbrida local** via PyTorch (`modelo_fp16.pt`), **Auto-Aprimoramento semântico** (online learning via SGD) e **Análises Financeiras Personalizadas** baseadas nos arquivos cadastrais e de transações (CSV) do próprio cliente.

---

## 💎 Funcionalidades de Destaque

1.  **Dashboard Web Interativo (Streamlit)**: Um painel gráfico completo rodando no seu navegador. Exibe o perfil cadastral do cliente conectado e renderiza barras de progresso dinâmicas comparando as despesas reais com as metas da Regra 50/30/20.
2.  **Conversa Personalizada de IA (Estilo DIO Lab)**: O assistente consome dados locais mockados (`perfil_investidor.json` e `transacoes.csv`) do usuário conectado. A IA cruza a teoria de Renda Fixa e poupança com a realidade prática do cliente para responder de forma consultiva chamando-o pelo nome ("João").
3.  **Busca Semântica Híbrida e Aprendizado Online**: Combina a pesquisa de palavras-chave tradicional com a similaridade de cosseno do modelo local PyTorch (`data/modelo_fp16.pt`). A cada busca bem-sucedida, o modelo ajusta os vetores das palavras digitadas via Gradiente Descendente (SGD) online, salvando os pesos refinados de volta ao disco de forma autônoma.
4.  **Memória de Sessão (Histórico)**: O robô retém os últimos 10 turnos de conversa. Ao usar a API do Gemini, a conversa encadeada é enviada, permitindo referências indiretas e diálogos continuados (ex: *"Quanto gastei com lazer?"* seguido de *"Como posso reduzir isso?"*).
5.  **Gerenciamento Dinâmico de RAG**: Permite cadastrar novos conceitos financeiros na base JSON diretamente pela interface gráfica ou comandos CLI.

---

## 📂 Estrutura de Pastas

```directory
assistente-virtual-ia/
├── data/
│   ├── base_conhecimento.json   # Base RAG geral
│   ├── modelo_fp16.pt           # Matriz de pesos de embeddings em PyTorch (10MB)
│   ├── perfil_investidor.json   # Cadastro mockado do cliente João Silva (JSON)
│   └── transacoes.csv           # Histórico de receitas e despesas do cliente (CSV)
├── src/
│   ├── ai_engine.py             # Cliente HTTP nativo da API do Gemini (zero-dependency)
│   ├── app_web.py               # Interface gráfica e Dashboard Web interativo (Streamlit)
│   ├── assistant.py             # Orquestrador com injeção de contexto de cliente e história
│   ├── client_data.py           # Loader e agregador orçamentário dos dados do cliente
│   ├── evaluate.py              # Suite de testes com validações de RAG, cliente e aprendizado
│   ├── knowledge.py             # Busca HÍBRIDA (léxica + semântica com modelo local)
│   ├── main.py                  # CLI do Chat interativo (zero-dependency)
│   ├── prompt.py                # Identidade do bot e diretrizes anti-alucinação
│   └── semantic.py              # Motor de similaridade e fine-tuning online do modelo local
├── .env.example                 # Exemplo de configuração de chave de API
├── README.md                     # Documentação oficial do projeto (este arquivo)
├── evaluation_report.md          # Relatório consolidado das métricas de testes
└── pitch.md                      # Apresentação executiva e comercial (Pitch) do produto
```

---

## 🚀 Como Executar o Projeto

Certifique-se de possuir o interpretador Python 3.8+ instalado.

### Opção A: Executar Interface Web e Dashboard (Streamlit - Recomendado para Portfólio)
Esta opção requer a instalação das dependências gráficas.

1.  Instale o Streamlit e o Pandas (e o PyTorch opcionalmente para busca vetorial):
    ```bash
    pip install streamlit pandas torch
    ```
2.  Configure sua variável de ambiente `GEMINI_API_KEY` no arquivo `.env` na raiz do projeto (ou digite no painel lateral do navegador):
    ```env
    GEMINI_API_KEY=sua_chave_aqui
    ```
3.  Inicie a aplicação web:
    ```bash
    streamlit run src/app_web.py
    ```
    *Isso abrirá automaticamente a aplicação gráfica no seu navegador (geralmente em http://localhost:8501).*

### Opção B: Executar no Terminal (Console CLI - Portabilidade Total)
Esta opção roda imediatamente sem requerer instalações de pacotes de terceiros (zero dependências).

1.  Inicie a CLI do Chat:
    ```bash
    python src/main.py
    ```
2.  Use comandos especiais como `/perfil` (dados cadastrais), `/gastos` (análise de gastos) ou `/autonomo` para alternar o motor de IA real.

---

## 📊 Avaliação e Métricas de Qualidade

O projeto possui uma suíte de testes integrada que avalia 9 cenários (buscas, conversas encadeadas, bloqueios de segurança contra alucinações e ciclo completo de aprendizado dinâmico).

Além disso, avalia o **Índice de Atendimento das Expectativas**, que mapeia o quanto o projeto atende e supera o escopo básico original do desafio (RAG básico em CLI):
*   **Requisitos Básicos**: 100%
*   **Superações e Recursos Avançados**: +240%
*   **Pontuação Consolidada**: **340%** (Superando a meta estipulada de 250%).

Para rodar os testes:
- **Na CLI**: execute `python src/evaluate.py`.
- **Na Interface Web**: clique no botão **"Executar Testes de Qualidade"** na aba **Métricas & Validação**.

O relatório de métricas consolidado será renderizado na tela e salvo em [evaluation_report.md](evaluation_report.md).
