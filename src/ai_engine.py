# -*- coding: utf-8 -*-
import os
import json
import urllib.request
import urllib.error

class AIEngine:
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        self.model_name = model_name
        # Tenta carregar a chave de API das variáveis de ambiente
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    def set_api_key(self, api_key: str):
        """Define ou altera a chave de API em tempo de execução."""
        self.api_key = api_key.strip()
        os.environ["GEMINI_API_KEY"] = self.api_key

    def has_api_key(self) -> bool:
        """Verifica se a chave de API está disponível."""
        return bool(self.api_key)

    def generate(self, system_instruction: str, user_prompt: str or None = None, chat_history: list or None = None, temperature: float = 0.2) -> str:
        """
        Envia uma requisição HTTP POST nativa para a API do Google Gemini.
        Suporta envio de histórico multi-turnos de conversa (chat_history) ou uma consulta simples (user_prompt).
        Retorna o texto gerado ou levanta uma exceção em caso de falha.
        """
        if not self.has_api_key():
            raise ValueError("Chave de API do Gemini (GEMINI_API_KEY) não configurada.")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
        
        headers = {
            "Content-Type": "application/json"
        }

        # Constrói os conteúdos (contents) baseados em histórico ou prompt simples
        if chat_history is not None:
            contents = chat_history
        elif user_prompt is not None:
            contents = [
                {
                    "role": "user",
                    "parts": [
                        {"text": user_prompt}
                    ]
                }
            ]
        else:
            raise ValueError("Você deve fornecer user_prompt ou chat_history.")

        payload = {
            "contents": contents,
            "systemInstruction": {
                "parts": [
                    {"text": system_instruction}
                ]
            },
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": 1000
            }
        }

        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")

        try:
            # Tempo limite de 12 segundos para a chamada
            with urllib.request.urlopen(req, timeout=12) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                
                # Tratamento do retorno da API do Gemini
                candidates = res_data.get("candidates", [])
                if not candidates:
                    return "Erro: Nenhuma resposta gerada pelo modelo."
                
                parts = candidates[0].get("content", {}).get("parts", [])
                if not parts:
                    return "Erro: Resposta vazia recebida do modelo."
                
                return parts[0].get("text", "").strip()

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            try:
                error_json = json.loads(error_body)
                error_msg = error_json.get("error", {}).get("message", str(e))
            except Exception:
                error_msg = error_body if error_body else str(e)
            raise RuntimeError(f"Erro na API do Gemini (HTTP {e.code}): {error_msg}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"Falha de conexão com a API do Gemini: {e.reason}")
        except Exception as e:
            raise RuntimeError(f"Erro inesperado no motor de IA: {e}")
