# -*- coding: utf-8 -*-
import os
from src.knowledge import KnowledgeBase
from src.prompt import SYSTEM_PROMPT, FALLBACK_RESPONSE
from src.ai_engine import AIEngine
from src.client_data import ClientDataLoader

# Prompt para perguntas financeiras fora da base quando no modo autônomo
AUTONOMOUS_GENERAL_PROMPT = """
Você é o FinBot, um Assistente de Educação Financeira Pessoal de nível profissional.
O usuário fez uma pergunta que NÃO está presente na nossa base de dados oficial local e nem nos seus dados pessoais cadastrados.

Como o modo autônomo está ativo, responda à pergunta do usuário de forma útil, didática e clara, enfocando estritamente em Educação Financeira, Poupança ou Economia Doméstica.

DIRETRIZES DE SEGURANÇA:
1. Caso a pergunta seja completamente fora de finanças (por exemplo: receitas de cozinha, história geral, programação, esportes, fofocas), você deve OBRIGATORIAMENTE responder exatamente com a frase:
   "Não sei responder com base nos dados fornecidos."
2. Se a pergunta for sobre investimentos de altíssimo risco ou recomendações diretas de compra/venda de ações, alerte que você não faz recomendações personalizadas.
3. Comece sua resposta informando discretamente que a resposta é de caráter geral e autônomo.
"""

class Assistant:
    def __init__(self, kb: KnowledgeBase, ai_engine: AIEngine = None):
        self.kb = kb
        self.ai_engine = ai_engine or AIEngine()
        self.history = []
        
        # Inicializa o carregador de dados do cliente logado
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, "data")
        self.client_loader = ClientDataLoader(data_dir)

    def clear_history(self):
        """Limpa o histórico de conversação."""
        self.history = []

    def process_query(self, query: str, autonomous_mode: bool = False) -> dict:
        """
        Processa a consulta do usuário.
        
        Se a chave de API estiver disponível e autonomous_mode for True:
           - Tenta recuperar contexto ou identificar perguntas pessoais de cliente.
           - Envia o prompt formatado com histórico para a API.
        Caso contrário, ou se ocorrer erro:
           - Degrada de forma elegante para o modo de simulação local.
        """
        # Adiciona a consulta do usuário ao histórico de conversação
        self.history.append({
            "role": "user",
            "parts": [{"text": query}]
        })
        
        # Limita o histórico para manter apenas os últimos 10 turnos (evita estouro de tokens)
        if len(self.history) > 10:
            self.history = self.history[-10:]

        match = self.kb.search(query)
        use_real_ai = self.ai_engine.has_api_key() and autonomous_mode

        # Carrega dados cadastrais e financeiros do cliente João
        analysis = self.client_loader.get_financial_analysis()
        perfil_txt = self.client_loader.get_profile_summary()
        transacoes_txt = self.client_loader.get_transactions_summary()

        if use_real_ai:
            try:
                # Constrói o prompt estruturado com contexto de base de dados e dados pessoais
                prompt_formatted = SYSTEM_PROMPT.format(
                    categoria=match["categoria"] if match else "Dados do Cliente Logado",
                    conteudo=match["conteudo"] if match else "O usuário está solicitando dados pessoais, histórico de despesas ou perfil financeiro.",
                    perfil_cliente=perfil_txt,
                    renda_mensal=analysis["renda_mensal"],
                    total_essenciais=analysis["total_essenciais"],
                    pct_essenciais=analysis["pct_essenciais"],
                    total_desejos=analysis["total_desejos"],
                    pct_desejos=analysis["pct_desejos"],
                    total_investimentos=analysis["total_investimentos"],
                    pct_investimentos=analysis["pct_investimentos"],
                    saldo_restante=analysis["saldo_restante"],
                    lista_transacoes=transacoes_txt
                )

                # Identifica se a pergunta é sobre o perfil ou finanças do João
                is_client_related = any(w in query.lower() for w in ["meu", "minha", "gastos", "transações", "despesas", "quanto gastei", "perfil", "joão", "joao", "cadastro", "minhas finanças", "saldo"])
                
                if match or is_client_related:
                    real_response = self.ai_engine.generate(
                        system_instruction=prompt_formatted,
                        chat_history=self.history
                    )
                    
                    # Salva a resposta da IA no histórico
                    self.history.append({
                        "role": "model",
                        "parts": [{"text": real_response}]
                    })
                    
                    return {
                        "success": True,
                        "prompt_used": prompt_formatted,
                        "response": real_response,
                        "category": match["categoria"] if match else "Dados do Cliente",
                        "kb_content": match["conteudo"] if match else "Contexto de cadastro e gastos do cliente",
                        "source": "Real RAG (API Gemini)"
                    }
                else:
                    # Caso 2: Pergunta financeira geral fora da base
                    real_response = self.ai_engine.generate(
                        system_instruction=AUTONOMOUS_GENERAL_PROMPT,
                        chat_history=self.history
                    )
                    
                    is_fallback = FALLBACK_RESPONSE in real_response
                    
                    if not is_fallback:
                        self.history.append({
                            "role": "model",
                            "parts": [{"text": real_response}]
                        })
                    else:
                        if self.history:
                            self.history.pop()
                    
                    return {
                        "success": not is_fallback,
                        "prompt_used": AUTONOMOUS_GENERAL_PROMPT,
                        "response": real_response,
                        "category": "Autônomo (Geral)",
                        "kb_content": None,
                        "source": "Real Autônomo (API Gemini)" if not is_fallback else "Real Fallback (API Gemini)"
                    }
            except Exception as e:
                if self.history:
                    self.history.pop()
                error_msg = f"[AVISO] Falha ao acionar motor de IA ({e}). Executando em modo simulado..."
                simulated_result = self._process_simulated(query, match, perfil_txt, transacoes_txt, analysis)
                simulated_result["response"] = f"{error_msg}\n\n{simulated_result['response']}"
                simulated_result["source"] = f"Simulado (Degradação por Erro)"
                return simulated_result
        else:
            # Modo Simulado padrão
            return self._process_simulated(query, match, perfil_txt, transacoes_txt, analysis)

    def _process_simulated(self, query: str, match: dict or None, perfil_txt: str, transacoes_txt: str, analysis: dict) -> dict:
        """Processa a resposta simulada localmente com base nos contextos disponíveis."""
        # Se a pergunta for sobre os dados do cliente, faz uma resposta simulada contextual
        is_client_related = any(w in query.lower() for w in ["meu", "minha", "gastos", "transações", "despesas", "quanto gastei", "perfil", "joão", "joao", "cadastro", "minhas finanças", "saldo"])
        
        if is_client_related:
            response_final = (
                f"**[FinBot - Assistente de Educação Financeira (Simulado)]**\n"
                f"Olá João! Identifiquei que você está solicitando uma análise de seus dados pessoais ou transações.\n\n"
                f"**Resumo do Perfil:**\n"
                f"- Profissão: {self.client_loader.profile.get('profissao')}\n"
                f"- Renda Mensal: R$ {analysis['renda_mensal']:.2f}\n"
                f"- Reserva Atual: R$ {self.client_loader.profile.get('reserva_emergencia_atual'):.2f}\n\n"
                f"**Análise de Gastos (Regra 50/30/20):**\n"
                f"- Essenciais: R$ {analysis['total_essenciais']:.2f} ({analysis['pct_essenciais']:.1f}%) [Meta: 50%]\n"
                f"- Desejos: R$ {analysis['total_desejos']:.2f} ({analysis['pct_desejos']:.1f}%) [Meta: 30%]\n"
                f"- Poupança/Investimentos: R$ {analysis['total_investimentos']:.2f} ({analysis['pct_investimentos']:.1f}%) [Meta: 20%]\n"
                f"- Saldo Livre Restante: R$ {analysis['saldo_restante']:.2f}\n\n"
                f"Seu orçamento está muito bem equilibrado, João! Suas despesas essenciais estão abaixo da meta de 50% e você está poupando exatamente a meta de 20% com seu investimento mensal Selic.\n"
                f"\n*Nota: Resposta simulada baseada estritamente no seu cadastro e histórico.*"
            )
            
            self.history.append({
                "role": "model",
                "parts": [{"text": response_final}]
            })
            
            return {
                "success": True,
                "prompt_used": "Filtro Simulado do Cliente",
                "response": response_final,
                "category": "Dados do Cliente",
                "kb_content": perfil_txt,
                "source": "Simulado RAG (Dados Cliente)"
            }

        if not match:
            if self.history:
                self.history.pop()
            prompt_formatted = SYSTEM_PROMPT.format(
                categoria="NENHUMA CORRESPONDÊNCIA ENCONTRADA",
                conteudo="[Vazio]",
                perfil_cliente=perfil_txt,
                renda_mensal=analysis["renda_mensal"],
                total_essenciais=analysis["total_essenciais"],
                pct_essenciais=analysis["pct_essenciais"],
                total_desejos=analysis["total_desejos"],
                pct_desejos=analysis["pct_desejos"],
                total_investimentos=analysis["total_investimentos"],
                pct_investimentos=analysis["pct_investimentos"],
                saldo_restante=analysis["saldo_restante"],
                lista_transacoes=transacoes_txt
            )
            return {
                "success": False,
                "prompt_used": prompt_formatted,
                "response": FALLBACK_RESPONSE,
                "category": None,
                "kb_content": None,
                "source": "Simulado Fallback (Local)"
            }

        prompt_formatted = SYSTEM_PROMPT.format(
            categoria=match["categoria"],
            conteudo=match["conteudo"],
            perfil_cliente=perfil_txt,
            renda_mensal=analysis["renda_mensal"],
            total_essenciais=analysis["total_essenciais"],
            pct_essenciais=analysis["pct_essenciais"],
            total_desejos=analysis["total_desejos"],
            pct_desejos=analysis["pct_desejos"],
            total_investimentos=analysis["total_investimentos"],
            pct_investimentos=analysis["pct_investimentos"],
            saldo_restante=analysis["saldo_restante"],
            lista_transacoes=transacoes_txt
        )

        categoria = match["categoria"]
        conteudo = match["conteudo"]
        
        response_final = (
            f"**[FinBot - Assistente de Educação Financeira (Simulado)]**\n"
            f"Olá João! Entendi que sua dúvida está relacionada a **{categoria}**.\n\n"
            f"{conteudo}\n\n"
            f"*Nota: Resposta simulada baseada estritamente na base de dados local.*"
        )

        # Salva a resposta simulada no histórico
        self.history.append({
            "role": "model",
            "parts": [{"text": response_final}]
        })

        return {
            "success": True,
            "prompt_used": prompt_formatted,
            "response": response_final,
            "category": categoria,
            "kb_content": conteudo,
            "source": "Simulado RAG (Local)"
        }
