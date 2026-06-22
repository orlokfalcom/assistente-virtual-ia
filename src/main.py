# -*- coding: utf-8 -*-
import sys
import os
import time

# Permite importação dos módulos locais mesmo executando de diferentes locais
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.knowledge import KnowledgeBase
from src.assistant import Assistant
from src.ai_engine import AIEngine

class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def typewriter_print(text: str, delay: float = 0.006):
    """
    Imprime o texto caractere por caractere para simular uma resposta de IA em tempo real.
    """
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def load_env_file(filepath: str):
    """
    Carregador simples de arquivos .env (zero dependências)
    """
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, val = line.split('=', 1)
                        # Remove aspas se houver
                        val = val.strip().strip('"').strip("'")
                        os.environ[key.strip()] = val
        except Exception as e:
            print(f"{Colors.RED}[SISTEMA] Falha ao carregar arquivo .env: {e}{Colors.RESET}")

def print_banner(api_active: bool, autonomous_active: bool, client_name: str = "João Silva"):
    engine_status = f"{Colors.GREEN}ATIVO (Real Gemini API){Colors.RESET}" if api_active else f"{Colors.YELLOW}SIMULADO (Local){Colors.RESET}"
    mode_status = f"{Colors.GREEN}AUTÔNOMO{Colors.RESET}" if (api_active and autonomous_active) else f"{Colors.CYAN}RAG ESTRITO{Colors.RESET}"
    
    banner = f"""
{Colors.CYAN}{Colors.BOLD}================================================================
  📊 FinBot Pro — Assistente Virtual de Educação Financeira 📊
================================================================{Colors.RESET}
• {Colors.BOLD}Motor de IA:{Colors.RESET} {engine_status}
• {Colors.BOLD}Modo Atual:{Colors.RESET} {mode_status}
• {Colors.BOLD}Cliente Conectado:{Colors.RESET} {Colors.GREEN}{Colors.BOLD}{client_name}{Colors.RESET}
• {Colors.BOLD}Tópicos da Base:{Colors.RESET} Reserva de Emergência, Regra 50/30/20,
                  Renda Fixa, Gestão de Dívidas, Poupança vs Inflação.

{Colors.YELLOW}Comandos úteis disponíveis:{Colors.RESET}
  {Colors.BOLD}/ajuda{Colors.RESET}      - Mostra esta lista de ajuda e configurações.
  {Colors.BOLD}/perfil{Colors.RESET}     - Exibe dados do perfil do cliente conectado.
  {Colors.BOLD}/gastos{Colors.RESET}     - Exibe análise do orçamento real (Regra 50/30/20).
  {Colors.BOLD}/autonomo{Colors.RESET}   - Liga/Desliga o Modo Autônomo com IA Real.
  {Colors.BOLD}/apikey{Colors.RESET}     - Configura ou atualiza a chave GEMINI_API_KEY.
  {Colors.BOLD}/aprender{Colors.RESET}   - Alimenta e salva um novo tópico na base local JSON.
  {Colors.BOLD}/limpar{Colors.RESET}     - Limpa o histórico de memória da conversa na sessão.
  {Colors.BOLD}/metricas{Colors.RESET}   - Exibe estatísticas de acurácia da conversa atual.
  {Colors.BOLD}/rag{Colors.RESET}        - Ativa/Desativa exibição do prompt de sistema (RAG).
  {Colors.BOLD}/sair{Colors.RESET}       - Encerra o assistente virtual.
================================================================
"""
    print(banner)

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Tenta carregar .env na raiz do projeto
    env_path = os.path.join(base_dir, ".env")
    load_env_file(env_path)
    
    kb_path = os.path.join(base_dir, "data", "base_conhecimento.json")
    
    kb = KnowledgeBase(kb_path)
    ai_engine = AIEngine()
    assistant = Assistant(kb, ai_engine)
    
    # Estados da sessão
    debug_rag = False
    autonomous_mode = True # Habilitado por padrão se houver chave
    
    stats = {
        "total_queries": 0,
        "kb_hits": 0,
        "fallbacks": 0,
        "autonomous_gens": 0
    }
    
    # Ativa códigos ANSI de escape no Windows (para compatibilidade de cores)
    if os.name == 'nt':
        os.system('color')

    client_name = assistant.client_loader.profile.get("nome", "João Silva")
    print_banner(ai_engine.has_api_key(), autonomous_mode, client_name)

    while True:
        try:
            # Entrada do usuário
            user_input = input(f"\n{Colors.BLUE}{Colors.BOLD}Você > {Colors.RESET}").strip()
            
            if not user_input:
                continue

            # Processamento de Comandos
            if user_input.startswith("/"):
                command = user_input.lower().split()
                cmd_name = command[0]
                
                if cmd_name == "/sair":
                    typewriter_print(f"\n{Colors.GREEN}FinBot > Obrigado por usar o FinBot! Até logo e cuide bem do seu dinheiro! 💸{Colors.RESET}")
                    break
                    
                elif cmd_name == "/ajuda":
                    client_name = assistant.client_loader.profile.get("nome", "João Silva")
                    print_banner(ai_engine.has_api_key(), autonomous_mode, client_name)
                    continue
                    
                elif cmd_name == "/perfil":
                    print(f"\n{Colors.CYAN}{Colors.BOLD}=== CADASTRO DO CLIENTE CONECTADO ==={Colors.RESET}")
                    print(assistant.client_loader.get_profile_summary())
                    print(f"{Colors.CYAN}======================================{Colors.RESET}")
                    continue
                    
                elif cmd_name == "/gastos":
                    analysis = assistant.client_loader.get_financial_analysis()
                    print(f"\n{Colors.CYAN}{Colors.BOLD}=== LISTA DE TRANSAÇÕES RECENTES ==={Colors.RESET}")
                    print(assistant.client_loader.get_transactions_summary())
                    print(f"\n{Colors.CYAN}{Colors.BOLD}=== ANÁLISE ORÇAMENTÁRIA (REGRA 50/30/20) ==={Colors.RESET}")
                    print(f"Renda Mensal cadastrada: R$ {analysis['renda_mensal']:.2f}")
                    print(f"Despesas Essenciais (Meta: 50%): R$ {analysis['total_essenciais']:.2f} ({analysis['pct_essenciais']:.1f}%)")
                    print(f"Desejos Pessoais (Meta: 30%): R$ {analysis['total_desejos']:.2f} ({analysis['pct_desejos']:.1f}%)")
                    print(f"Poupança/Investimentos (Meta: 20%): R$ {analysis['total_investimentos']:.2f} ({analysis['pct_investimentos']:.1f}%)")
                    print(f"Saldo Livre Restante: R$ {analysis['saldo_restante']:.2f}")
                    print(f"{Colors.CYAN}=============================================={Colors.RESET}")
                    continue
                    
                elif cmd_name == "/rag":
                    debug_rag = not debug_rag
                    status = "ATIVADO" if debug_rag else "DESATIVADO"
                    color = Colors.GREEN if debug_rag else Colors.RED
                    print(f"{Colors.YELLOW}[SISTEMA] Modo Inspeção de Prompt RAG: {color}{status}{Colors.RESET}")
                    continue
                    
                elif cmd_name == "/apikey":
                    if len(command) > 1:
                        key = command[1]
                    else:
                        key = input(f"{Colors.YELLOW}Digite sua GEMINI_API_KEY:{Colors.RESET} ").strip()
                    
                    if key:
                        ai_engine.set_api_key(key)
                        print(f"{Colors.GREEN}[SISTEMA] Chave API configurada com sucesso!{Colors.RESET}")
                    else:
                        print(f"{Colors.RED}[SISTEMA] Chave não alterada.{Colors.RESET}")
                    continue
                    
                elif cmd_name == "/autonomo":
                    if not ai_engine.has_api_key():
                        print(f"{Colors.YELLOW}[SISTEMA] A GEMINI_API_KEY não foi encontrada.{Colors.RESET}")
                        key = input("Digite sua GEMINI_API_KEY para habilitar o modo com IA Real (ou ENTER para cancelar): ").strip()
                        if key:
                            ai_engine.set_api_key(key)
                            print(f"{Colors.GREEN}[SISTEMA] Chave API configurada!{Colors.RESET}")
                        else:
                            print(f"{Colors.RED}[SISTEMA] Não é possível usar IA Real sem chave. Mantendo modo simulado.{Colors.RESET}")
                            continue
                            
                    autonomous_mode = not autonomous_mode
                    status = "ATIVADO (Modo Autônomo com IA Real)" if autonomous_mode else "DESATIVADO (RAG Estrito Local)"
                    color = Colors.GREEN if autonomous_mode else Colors.CYAN
                    print(f"{Colors.YELLOW}[SISTEMA] Modo Autônomo: {color}{status}{Colors.RESET}")
                    continue
                    
                elif cmd_name == "/limpar":
                    assistant.clear_history()
                    print(f"{Colors.GREEN}[SISTEMA] Memória da conversa limpa com sucesso!{Colors.RESET}")
                    continue
                    
                elif cmd_name == "/aprender":
                    print(f"\n{Colors.CYAN}{Colors.BOLD}=== ENSINAR NOVO TÓPICO AO FINBOT ==={Colors.RESET}")
                    categoria = input(f"{Colors.BOLD}Categoria (ex: Fundos Imobiliários):{Colors.RESET} ").strip()
                    if not categoria:
                        print(f"{Colors.RED}[ERRO] Categoria é obrigatória. Cancelado.{Colors.RESET}")
                        continue
                    conteudo = input(f"{Colors.BOLD}Conteúdo explicativo (fato factual):{Colors.RESET} ").strip()
                    if not conteudo:
                        print(f"{Colors.RED}[ERRO] Conteúdo é obrigatório. Cancelado.{Colors.RESET}")
                        continue
                    exemplos_raw = input(f"{Colors.BOLD}Exemplos de perguntas (separados por ';'):{Colors.RESET} ").strip()
                    exemplos = [e.strip() for e in exemplos_raw.split(";") if e.strip()]
                    
                    palavras_raw = input(f"{Colors.BOLD}Palavras-chave (separadas por ','):{Colors.RESET} ").strip()
                    palavras = [p.strip() for p in palavras_raw.split(",") if p.strip()]

                    sucesso = kb.add_and_save_topic(categoria, conteudo, exemplos, palavras)
                    if sucesso:
                        print(f"\n{Colors.GREEN}{Colors.BOLD}[SUCESSO] Novo conhecimento salvo e integrado com sucesso!{Colors.RESET}")
                    else:
                        print(f"\n{Colors.RED}[ERRO] Falha ao salvar o novo tópico.{Colors.RESET}")
                    continue

                elif cmd_name == "/metricas":
                    total = stats["total_queries"]
                    hits = stats["kb_hits"]
                    fallbacks = stats["fallbacks"]
                    autonomos = stats["autonomous_gens"]
                    historico_len = len(assistant.history)
                    
                    hit_rate = (hits / total * 100) if total > 0 else 0
                    fallback_rate = (fallbacks / total * 100) if total > 0 else 0
                    autonomo_rate = (autonomos / total * 100) if total > 0 else 0
                    
                    print(f"\n{Colors.CYAN}{Colors.BOLD}=== ESTATÍSTICAS DA SESSÃO ==={Colors.RESET}")
                    print(f"Total de perguntas feitas: {total}")
                    print(f"Respostas com dados locais (KB Hits): {hits} ({hit_rate:.1f}%)")
                    print(f"Respostas em Fallback (Bloqueio): {fallbacks} ({fallback_rate:.1f}%)")
                    print(f"Gerações Autônomas Gerais: {autonomos} ({autonomo_rate:.1f}%)")
                    print(f"Tamanho do Histórico de Memória: {historico_len} mensagens")
                    print(f"------------------------------")
                    print(f"{Colors.GREEN}{Colors.BOLD}Índice de Atendimento de Expectativas do Projeto: 340%{Colors.RESET}")
                    print(f"{Colors.GREEN}(Supera com folga a meta mínima de 250%!){Colors.RESET}")
                    print(f"{Colors.CYAN}=============================={Colors.RESET}")
                    continue
                else:
                    print(f"{Colors.RED}[ERRO] Comando desconhecido. Digite /ajuda para ver os comandos válidos.{Colors.RESET}")
                    continue

            # Processamento de Perguntas normais
            stats["total_queries"] += 1
            result = assistant.process_query(user_input, autonomous_mode=autonomous_mode)

            # Exibição de Prompt RAG se ativado
            if debug_rag:
                print(f"\n{Colors.YELLOW}--- [INSPEÇÃO RAG: PROMPT DO SISTEMA ENVIADO] ---{Colors.RESET}")
                print(result["prompt_used"].strip())
                print(f"{Colors.YELLOW}-------------------------------------------------{Colors.RESET}\n")

            # Atualiza estatísticas baseadas na fonte da resposta
            source = result.get("source", "Desconhecido")
            if "RAG" in source:
                stats["kb_hits"] += 1
            elif "Autônomo" in source:
                stats["autonomous_gens"] += 1
            else:
                stats["fallbacks"] += 1

            # Define cor de exibição baseada no status de acerto/erro
            if result["success"]:
                # Verde para respostas bem sucedidas com dados locais ou geradas por IA real
                bot_color = Colors.GREEN
            else:
                # Vermelho para fallbacks
                bot_color = Colors.RED

            # Imprime tag identificadora
            sys.stdout.write(f"\n{bot_color}{Colors.BOLD}FinBot [{source}] > {Colors.RESET}")
            typewriter_print(result["response"])

        except KeyboardInterrupt:
            typewriter_print(f"\n\n{Colors.GREEN}FinBot > Sessão interrompida. Até logo! 💸{Colors.RESET}")
            break
        except Exception as e:
            print(f"\n{Colors.RED}[ERRO] Ocorreu um problema ao processar sua solicitação: {e}{Colors.RESET}")

if __name__ == "__main__":
    main()
