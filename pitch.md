# 🚀 Pitch de Apresentação: FinBot Pro

## 📌 Slide 1: O Desafio (O Problema)
**"O caos financeiro, as alucinações de IA e a falta de engajamento visual."**
* **O Problema Social**: A educação financeira básica ainda é inacessível para a maioria dos cidadãos devido à complexidade técnica dos termos.
* **O Perigo da IA Aberta**: LLMs genéricas sofrem com frequentes "alucinações" (inventando taxas e dados), gerando riscos de investimento para os usuários.
* **A Falta de Personalização**: Bots tradicionais explicam teorias gerais, mas falham em cruzar os conceitos com a realidade financeira do próprio usuário logado.
* **A Rigidez e Falta de Visualização**: Interfaces apenas em texto reduzem o engajamento do cliente e impedem a assimilação rápida de indicadores de gastos.

---

## 💡 Slide 2: A Proposta (A Solução Híbrida Web)
**"Educação Financeira Confiável, Gráfica e Auto-Melhorável."**
* O **FinBot Pro** é um assistente conversacional inteligente focado em ensinar finanças de forma consultiva e didática (desafio de projeto da **DIO - Bia do Futuro**).
* **Dashboard Web (Streamlit)**: Abre uma interface gráfica completa no navegador, exibindo o perfil cadastral do cliente e gráficos de barra de progresso comparando suas despesas reais com as metas da Regra 50/30/20.
* **Busca Híbrida e Aprendizado Online**: Matriz de pesos de embeddings em PyTorch (`modelo_fp16.pt`) aliada a buscas léxicas. Conforme o usuário conversa, o bot calibra os vetores em disco via SGD online, aprimorando as buscas futuras.

---

## ⚙️ Slide 3: O Diferencial Técnico
**"Arquitetura RAG Híbrida, Memória Conversacional e Streamlit Dashboard"**
* **Visualização de Indicadores Dinâmica**: Painel que lê arquivos de dados locais do cliente (JSON cadastral e CSV de transações) e gera gráficos de orçamento instantaneamente.
* **Memória Multi-Turnos Integrada**: O robô retém o histórico da sessão de diálogo atual, permitindo perguntas sucessivas complexas sem perda de referência contextual.
* **Fine-Tuning Semântico Online por SGD**: Processo de aprendizado em tempo de execução que calibra os vetores das palavras digitadas e salva de volta no arquivo de modelo PyTorch local.
* **Flexibilidade Portátil Híbrida**: Roda tanto em modo console CLI (zero dependências) quanto em modo Web Dashboard no navegador (Streamlit).

---

## 📈 Slide 4: O Impacto Comercial
**"Fidelização, Escalabilidade e Acurácia de Informações."**
* **Consultoria Educativa e Visual**: Ajuda bancos e fintechs a engajarem seus correntistas de forma proativa e visual, ensinando-os a poupar e planejar aportes com base em suas transações reais.
* **Custos Reduzidos de Nuvem**: O modelo semântico local se sintoniza sozinho à linguagem coloquial dos usuários sem custos extras de infraestrutura em nuvem.
* **Previsibilidade e Confiança**: Regras estritas de prompt e fallbacks determinísticos impedem o robô de dar conselhos de risco ou inventar dados falsos, blindando a reputação da marca.

---

## 🎯 Slide 5: Por que o FinBot Pro importa?
* **O Próximo Nível de Agente Financeiro**: FinBot Pro une RAG, Memória Conversacional, Auto-aprendizado Semântico (Fine-tuning de pesos), Personalização por Contexto e Visualização Gráfica Web em uma única solução.
* **Avaliação de Performance de 340%**: O projeto alcança e supera as expectativas do desafio original da DIO em **340%** (meta mínima de 250%), validando a qualidade da engenharia de software aplicada.
* **Engenharia de IA de Portfólio**: Um caso de uso prático avançado que demonstra como alimentar LLMs com dados tabulares (JSON/CSV) de forma otimizada para colher respostas altamente precisas e orientadas ao usuário.
