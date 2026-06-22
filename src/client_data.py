# -*- coding: utf-8 -*-
import json
import csv
import os

class ClientDataLoader:
    def __init__(self, data_dir: str):
        self.profile_path = os.path.join(data_dir, "perfil_investidor.json")
        self.transactions_path = os.path.join(data_dir, "transacoes.csv")
        self.profile = self.load_profile()
        self.transactions = self.load_transactions()

    def load_profile(self) -> dict:
        """Carrega dados cadastrais do cliente."""
        if not os.path.exists(self.profile_path):
            return {}
        try:
            with open(self.profile_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    return {}
                return data
        except Exception as e:
            print(f"Erro ao carregar perfil do cliente: {e}")
            return {}

    def load_transactions(self) -> list:
        """Carrega histórico de transações em CSV."""
        if not os.path.exists(self.transactions_path):
            return []
        transactions = []
        try:
            with open(self.transactions_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        # Conversão resiliente de valores
                        row["valor"] = float(row["valor"]) if row.get("valor") is not None else 0.0
                        transactions.append(row)
                    except ValueError:
                        # Ignora linha corrompida mas não quebra o carregador inteiro
                        print(f"[AVISO] Ignorando linha de transação inválida: {row}")
            return transactions
        except Exception as e:
            print(f"Erro ao carregar transações: {e}")
            return []

    def get_profile_summary(self) -> str:
        """Retorna uma apresentação em texto legível do cadastro do cliente."""
        if not self.profile:
            return "Nenhum perfil de cliente conectado."
        p = self.profile
        
        nome = p.get('nome', 'João Silva') or 'João Silva'
        idade = p.get('idade', 32) or 32
        profissao = p.get('profissao', 'Não informada') or 'Não informada'
        renda_mensal = p.get('renda_mensal', 0.0) or 0.0
        perfil = p.get('perfil_investidor', 'Não definido') or 'Não definido'
        objetivo = p.get('objetivo_principal', 'Não definido') or 'Não definido'
        patrimonio = p.get('patrimonio_total', 0.0) or 0.0
        reserva = p.get('reserva_emergencia_atual', 0.0) or 0.0
        aceita_risco = p.get('aceita_risco', False) or False

        return (
            f"Nome: {nome}\n"
            f"Idade: {idade} anos\n"
            f"Profissão: {profissao}\n"
            f"Renda Mensal: R$ {renda_mensal:.2f}\n"
            f"Perfil de Investidor: {str(perfil).upper()}\n"
            f"Objetivo Principal: {objetivo}\n"
            f"Patrimônio Total: R$ {patrimonio:.2f}\n"
            f"Reserva de Emergência Atual: R$ {reserva:.2f}\n"
            f"Aceita Risco de Investimento: {'Sim' if aceita_risco else 'Não'}"
        )

    def get_transactions_summary(self) -> str:
        """Retorna a lista de transações recentes formatada em texto."""
        if not self.transactions:
            return "Nenhuma transação recente registrada."
        lines = []
        for t in self.transactions:
            simbolo = "+" if t.get("tipo") == "entrada" else "-"
            descricao = t.get("descricao", "Sem descrição")
            categoria = t.get("categoria", "Sem categoria")
            valor = t.get("valor", 0.0) or 0.0
            data = t.get("data", "Sem data")
            lines.append(f"- {data}: {descricao} ({categoria}) | {simbolo} R$ {valor:.2f}")
        return "\n".join(lines)

    def get_financial_analysis(self) -> dict:
        """Realiza agregação orçamentária dos gastos sob a Regra 50/30/20."""
        income = self.profile.get("renda_mensal", 0.0)
        if income is None:
            income = 0.0
        
        essenciais = 0.0
        desejos = 0.0
        investimentos = 0.0
        
        # Mapeamento de categorias sob a Regra 50/30/20
        cat_essenciais = {"moradia", "alimentacao", "contas", "saude"}
        cat_desejos = {"lazer"}
        cat_investimentos = {"investimento"}

        for t in self.transactions:
            if t.get("tipo") == "saida":
                cat = t.get("categoria", "").lower()
                val = t.get("valor", 0.0) or 0.0
                if cat in cat_essenciais:
                    essenciais += val
                elif cat in cat_desejos:
                    desejos += val
                elif cat in cat_investimentos:
                    investimentos += val

        pct_essenciais = (essenciais / income * 100) if income > 0 else 0.0
        pct_desejos = (desejos / income * 100) if income > 0 else 0.0
        pct_investimentos = (investimentos / income * 100) if income > 0 else 0.0
        total_gastos = essenciais + desejos + investimentos
        saldo_livre = income - total_gastos

        return {
            "renda_mensal": income,
            "total_essenciais": essenciais,
            "pct_essenciais": pct_essenciais,
            "total_desejos": desejos,
            "pct_desejos": pct_desejos,
            "total_investimentos": investimentos,
            "pct_investimentos": pct_investimentos,
            "total_gastos": total_gastos,
            "saldo_restante": saldo_livre
        }
