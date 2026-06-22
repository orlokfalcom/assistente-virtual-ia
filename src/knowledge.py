# -*- coding: utf-8 -*-
import json
import os
import unicodedata
from src.semantic import SemanticSearchEngine

def normalize_text(text: str) -> str:
    """
    Remove acentos e converte o texto para minúsculas para correspondência robusta.
    """
    if not text:
        return ""
    text = text.lower().strip()
    normalized = unicodedata.normalize('NFKD', text)
    return "".join(c for c in normalized if not unicodedata.combining(c))

class KnowledgeBase:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = self.load_data()
        
        # Inicializa o motor de busca semântica local
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, "data", "modelo_fp16.pt")
        self.semantic_engine = SemanticSearchEngine(model_path)

    def load_data(self) -> dict:
        """
        Carrega o arquivo JSON da base de conhecimento de forma segura.
        """
        if not os.path.exists(self.filepath):
            return {"topicos": []}
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    return {"topicos": []}
                return data
        except Exception as e:
            print(f"Erro ao carregar base de conhecimento: {e}")
            return {"topicos": []}

    def search(self, query: str) -> dict or None:
        """
        Busca o tópico mais relevante utilizando busca HÍBRIDA:
        Combina pontuação léxica (palavras-chave) com similaridade semântica (cosseno).
        Retorna o dicionário do tópico correspondente.
        """
        normalized_query = normalize_text(query)
        query_words = set(normalized_query.split())
        
        if not query_words:
            return None

        best_match = None
        max_score = 0.0

        for topico in self.data.get("topicos", []):
            # Pontuação inicial léxica (Keyword-based)
            score = 0.0
            
            # 1. Correspondência nas palavras-chave (peso maior)
            for kw in topico.get("palavras_chave", []):
                norm_kw = normalize_text(kw)
                # Verifica se a palavra-chave inteira está contida na consulta
                if norm_kw in normalized_query:
                    score += 5.0
                else:
                    # Verifica interseção de palavras individuais da palavra-chave
                    kw_words = set(norm_kw.split())
                    intersection = query_words.intersection(kw_words)
                    if intersection:
                        score += len(intersection) * 1.5

            # 2. Correspondência nos exemplos de perguntas (peso médio)
            for ex in topico.get("exemplos", []):
                norm_ex = normalize_text(ex)
                if norm_ex in normalized_query:
                    score += 4.0
                else:
                    ex_words = set(norm_ex.split())
                    intersection = query_words.intersection(ex_words)
                    if intersection:
                        score += len(intersection) * 1.0

            # 3. Correspondência na categoria (peso menor)
            norm_cat = normalize_text(topico.get("categoria", ""))
            if norm_cat in normalized_query:
                score += 3.0
            else:
                cat_words = set(norm_cat.split())
                intersection = query_words.intersection(cat_words)
                if intersection:
                    score += len(intersection) * 0.5

            # 4. Busca Semântica (Similaridade de Cosseno do Modelo local modelo_fp16.pt)
            topic_text = f"{topico.get('categoria', '')} {topico.get('conteudo', '')} {' '.join(topico.get('exemplos', []))}"
            sem_score = self.semantic_engine.calculate_similarity(query, topic_text)
            
            # Se a similaridade semântica for relevante (> 0.2), adiciona um boost ao score
            if sem_score > 0.2:
                score += sem_score * 8.0

            # Atualiza o melhor match se ultrapassar o limiar de pontuação mínima
            if score > max_score and score >= 2.0:
                max_score = score
                best_match = topico

        # Se encontrar uma correspondência factual, realiza fine-tuning online do modelo local
        if best_match:
            self.semantic_engine.fine_tune_online(query, best_match["categoria"])

        return best_match

    def add_and_save_topic(self, categoria: str, conteudo: str, exemplos: list, palavras_chave: list) -> bool:
        """
        Adiciona ou atualiza um tópico na base de conhecimento em memória e persiste no arquivo JSON local.
        """
        categoria = categoria.strip()
        conteudo = conteudo.strip()
        exemplos = [ex.strip() for ex in exemplos if ex.strip()]
        palavras_chave = [kw.strip().lower() for kw in palavras_chave if kw.strip()]

        if not categoria or not conteudo:
            return False

        # Verifica se já existe uma categoria idêntica (case-insensitive)
        for topico in self.data.get("topicos", []):
            if topico.get("categoria", "").lower() == categoria.lower():
                topico["conteudo"] = conteudo
                # Merge lists, keeping unique items
                topico["exemplos"] = list(set(topico.get("exemplos", []) + exemplos))
                topico["palavras_chave"] = list(set(topico.get("palavras_chave", []) + palavras_chave))
                break
        else:
            # Cria novo tópico
            novo_topico = {
                "categoria": categoria,
                "conteudo": conteudo,
                "exemplos": exemplos,
                "palavras_chave": palavras_chave
            }
            self.data.setdefault("topicos", []).append(novo_topico)

        # Salva o arquivo JSON no disco
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Erro ao salvar arquivo JSON: {e}")
            return False
