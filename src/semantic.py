# -*- coding: utf-8 -*-
import os
import math

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

class SemanticSearchEngine:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.is_active = False
        
        if TORCH_AVAILABLE:
            if os.path.exists(self.model_path):
                try:
                    # Carrega o modelo PyTorch de forma segura no dispositivo CPU
                    # map_location='cpu' garante compatibilidade em qualquer hardware
                    self.model = torch.load(self.model_path, map_location=torch.device('cpu'))
                    
                    # Se o modelo for um módulo PyTorch (nn.Module), entra em modo avaliação
                    if isinstance(self.model, nn.Module):
                        self.model.eval()
                        
                    self.is_active = True
                    print(f"[SISTEMA] Motor de Busca Semântica Ativado (PyTorch com modelo local).")
                except Exception as e:
                    print(f"[AVISO] Não foi possível ler o arquivo de modelo PyTorch '{model_path}': {e}.")
                    print(f"[SISTEMA] Motor Semântico em Modo de Degradação (Jaccard).")
            else:
                print(f"[AVISO] Arquivo de modelo '{model_path}' não encontrado.")
                print(f"[SISTEMA] Motor Semântico em Modo de Degradação (Jaccard).")
        else:
            print(f"[INFO] PyTorch não instalado no ambiente. Ativando busca semântica em Modo de Degradação (Jaccard).")

    def _get_pure_python_vector(self, text: str) -> dict:
        """Cria uma contagem de frequência de termos para similaridade cosseno em Python puro."""
        words = text.lower().split()
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        return freq

    def _cosine_similarity_pure_python(self, text1: str, text2: str) -> float:
        """Calcula similaridade de cosseno baseada em frequência de palavras em Python puro."""
        vec1 = self._get_pure_python_vector(text1)
        vec2 = self._get_pure_python_vector(text2)
        
        intersection = set(vec1.keys()) & set(vec2.keys())
        numerator = sum(vec1[x] * vec2[x] for x in intersection)
        
        sum1 = sum(vec1[x]**2 for x in vec1.keys())
        sum2 = sum(vec2[x]**2 for x in vec2.keys())
        
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        
        if not denominator:
            return 0.0
        return float(numerator) / denominator

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calcula a pontuação de similaridade semântica entre dois textos.
        Tenta usar o modelo PyTorch carregado, caso contrário usa a similaridade de cosseno em Python puro.
        """
        if not text1 or not text2:
            return 0.0

        if self.is_active and self.model is not None:
            try:
                # Cenário A: O modelo é um dicionário contendo mapeamento de vetores de palavras
                if isinstance(self.model, dict):
                    return self._calculate_word_embeddings_similarity(text1, text2)
                
                # Cenário B: O modelo possui o método encode() direto (como SentenceTransformers)
                elif hasattr(self.model, 'encode'):
                    with torch.no_grad():
                        embeddings = self.model.encode([text1, text2])
                        # Converte para tensores se vier como array numpy
                        if not isinstance(embeddings, torch.Tensor):
                            embeddings = torch.tensor(embeddings)
                        
                        cos = nn.functional.cosine_similarity(embeddings[0].unsqueeze(0), embeddings[1].unsqueeze(0))
                        return float(cos.item())

                # Cenário C: Caso seja um nn.Module geral sem encoder explícito, tenta forward
                elif isinstance(self.model, nn.Module):
                    # Se não puder inferir o forward genérico, cai para similaridade matemática local
                    return self._cosine_similarity_pure_python(text1, text2)

            except Exception as e:
                # Evita falhas no RAG caso a inferência do modelo específico de PyTorch falhe
                return self._cosine_similarity_pure_python(text1, text2)
        
        # Fallback de busca de texto matemática sem PyTorch
        return self._cosine_similarity_pure_python(text1, text2)

    def _calculate_word_embeddings_similarity(self, text1: str, text2: str) -> float:
        """Calcula a similaridade média baseada no dicionário de vetores do PyTorch."""
        vec1 = self._get_text_average_vector(text1)
        vec2 = self._get_text_average_vector(text2)
        
        if vec1 is None or vec2 is None:
            return 0.0
            
        with torch.no_grad():
            cos = torch.nn.functional.cosine_similarity(vec1.unsqueeze(0), vec2.unsqueeze(0))
            return float(cos.item())

    def _get_text_average_vector(self, text: str):
        """Retorna o vetor médio das palavras contidas no texto utilizando o modelo carregado."""
        words = text.lower().split()
        vectors = []
        
        for word in words:
            # Verifica se o modelo (dicionário de vetores) possui o termo
            if word in self.model:
                vec = self.model[word]
                if not isinstance(vec, torch.Tensor):
                    vec = torch.tensor(vec)
                vectors.append(vec)
                
        if not vectors:
            return None
            
        # Empilha e calcula a média dos vetores das palavras
        stacked = torch.stack(vectors)
        return torch.mean(stacked, dim=0)

    def fine_tune_online(self, query: str, category_name: str, learning_rate: float = 0.05) -> bool:
        """
        Aprimora o modelo semântico local ajustando os vetores das palavras da consulta 
        na direção do vetor da categoria correspondente (Aprendizado Online via Gradiente Descendente).
        Salva o modelo sintonizado (fine-tuned) de volta no disco.
        """
        if not self.is_active or self.model is None:
            return False

        try:
            category_vector = self._get_text_average_vector(category_name)
            if category_vector is None:
                return False

            # Se for dicionário de vetores de termos (Embeddings)
            if isinstance(self.model, dict):
                words = query.lower().split()
                updated_count = 0
                for word in words:
                    if word in self.model:
                        word_vec = self.model[word]
                        if not isinstance(word_vec, torch.Tensor):
                            word_vec = torch.tensor(word_vec)
                        
                        # Gradiente descendente local: aproxima o vetor da palavra ao vetor da categoria
                        self.model[word] = word_vec + learning_rate * (category_vector - word_vec)
                        updated_count += 1
                
                if updated_count > 0:
                    # Salva os novos pesos de volta ao modelo local no disco
                    torch.save(self.model, self.model_path)
                    return True

            return False
        except Exception as e:
            print(f"[AVISO] Falha ao ajustar modelo semântico online: {e}")
            return False
