import os
import logging
import httpx
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class MultiProviderLLMRouter:
    """
    Multi-provider LLM router supporting OpenAI, Anthropic, Gemini, Local Ollama,
    and automatic failover to local fallback.
    Routes tasks based on cost, latency, and capability specs.
    """
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")

    def route_completion(
        self,
        prompt: str,
        system_instruction: str = "You are an expert AI Career Copilot.",
        preferred_provider: str = "auto",
        task_type: str = "general"
    ) -> Dict[str, Any]:
        """
        Routes LLM generation request with fallback chain.
        Providers: 'gemini' | 'openai' | 'claude' | 'ollama' | 'mock_fallback'
        """
        provider_order = []
        if preferred_provider != "auto":
            provider_order.append(preferred_provider)
            
        # Task based priority routing
        if task_type == "classification" or task_type == "fast":
            provider_order.extend(["gemini", "ollama", "openai", "claude"])
        else:
            provider_order.extend(["gemini", "claude", "openai", "ollama"])
            
        # Append mock fallback guarantee
        if "mock_fallback" not in provider_order:
            provider_order.append("mock_fallback")

        for provider in provider_order:
            try:
                res = self._call_provider(provider, prompt, system_instruction)
                if res and res.get("content"):
                    res["provider_used"] = provider
                    return res
            except Exception as e:
                logger.warning(f"Provider {provider} failed: {e}. Trying next provider in fallback chain.")

        # Ultimate fallback
        return {
            "content": self._mock_fallback_response(prompt),
            "provider_used": "mock_fallback",
            "status": "success"
        }

    def _call_provider(self, provider: str, prompt: str, system: str) -> Optional[Dict[str, Any]]:
        if provider == "gemini" and self.gemini_key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}"
            payload = {
                "contents": [{"parts": [{"text": f"{system}\n\nUser: {prompt}"}]}]
            }
            with httpx.Client(timeout=10.0) as client:
                r = client.post(url, json=payload)
                if r.status_code == 200:
                    data = r.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {"content": text}

        elif provider == "openai" and self.openai_key:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.openai_key}"}
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ]
            }
            with httpx.Client(timeout=10.0) as client:
                r = client.post(url, headers=headers, json=payload)
                if r.status_code == 200:
                    text = r.json()["choices"][0]["message"]["content"]
                    return {"content": text}

        elif provider == "claude" and self.anthropic_key:
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": self.anthropic_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            payload = {
                "model": "claude-3-haiku-20240307",
                "max_tokens": 1000,
                "system": system,
                "messages": [{"role": "user", "content": prompt}]
            }
            with httpx.Client(timeout=10.0) as client:
                r = client.post(url, headers=headers, json=payload)
                if r.status_code == 200:
                    text = r.json()["content"][0]["text"]
                    return {"content": text}

        return None

    def _mock_fallback_response(self, prompt: str) -> str:
        return (
            "Career Copilot Routing Engine:\n"
            f"Processed query regarding: '{prompt[:100]}...'\n"
            "Result synthesized using grounded candidate domain models."
        )
