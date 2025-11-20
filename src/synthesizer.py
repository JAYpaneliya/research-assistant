# src/synthesizer.py
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

class Synthesizer:
    """
    Synthesizer: takes a user_question and search_results and returns
    a synthesized answer and list of sources used.
    Uses OpenRouter for LLM calls.
    """

    def __init__(self):
        # Read endpoint from env (if provided)
        endpoint_env = os.getenv("OPENROUTER_ENDPOINT", "").strip()

        # --------- HARDEN ENDPOINT TO AVOID BAD HOSTS ---------
        # We FORCE any OpenRouter endpoint to use the working host.
        # This completely avoids 'api.openrouter.ai' DNS issues.
        if "openrouter" in endpoint_env:
            # No matter what they wrote (api.openrouter.ai, openrouter.api.ai, etc),
            # we normalize to the known-good base:
            endpoint = "https://openrouter.ai/api/v1"
        else:
            # If nothing provided, also default to the good base
            endpoint = "https://openrouter.ai/api/v1"

        # Strip trailing slash for safety
        self.openrouter_endpoint = endpoint.rstrip("/")

        # API key + model
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "gpt-4o-mini")

        # tuning params
        self.max_tokens = int(os.getenv("SYNTH_MAX_TOKENS", "700"))
        self.temperature = float(os.getenv("SYNTH_TEMPERATURE", "0.2"))

    def synthesize(self, user_question: str, search_results: list) -> dict:
        """
        Args:
            user_question: original question string
            search_results: list of dicts from search_handler.search(...)
        Returns:
            dict with keys:
                - 'answer': synthesized text
                - 'sources_used': list of {title, url}
        """
        if not self.openrouter_key:
            raise RuntimeError("OPENROUTER_API_KEY not set in environment")

        # Build chat messages
        messages = self._build_messages(user_question, search_results)

        # Call OpenRouter
        answer_text = self._call_openrouter(messages)

        # Build sources list
        sources_used = []
        for r in search_results[:10]:
            entry = {}
            if isinstance(r, dict):
                entry["title"] = r.get("title") or r.get("name") or ""
                entry["url"] = r.get("url") or r.get("link") or ""
            else:
                entry["title"] = str(r)[:120]
                entry["url"] = ""
            sources_used.append(entry)

        return {
            "answer": answer_text,
            "sources_used": sources_used,
        }

    def _build_messages(self, user_question: str, search_results: list):
        system_prompt = (
            "You are a helpful research assistant. Use the provided search snippets and citations "
            "to produce a concise, factual answer. When possible, include brief citations or mention "
            "which source (title or url) the information came from. Keep the answer readable and "
            "suitable for a general audience."
        )

        snippets = []
        for r in search_results[:6]:
            if isinstance(r, dict):
                title = r.get("title", "")
                url = r.get("url", r.get("link", ""))
                snippet = r.get("snippet", "") or r.get("summary", "") or ""
                snippets.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet}")
            else:
                snippets.append(str(r))

        search_text = "\n\n---\n\n".join(snippets) if snippets else "No search snippets available."

        user_prompt = (
            f"User question: {user_question}\n\n"
            f"Search results (top snippets):\n{search_text}\n\n"
            "Using the above snippets, write a clear, well-structured answer to the user's question. "
            "If information is uncertain or not found in snippets, say so. Keep the answer to ~3-8 paragraphs "
            "and if possible, reference sources by title or URL."
        )

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    def _call_openrouter(self, messages: list) -> str:
        """
        Call OpenRouter's chat/completions endpoint and return the assistant content string.
        """
        if not self.openrouter_key:
            raise RuntimeError("OPENROUTER_API_KEY not set in environment")

        url = self.openrouter_endpoint + "/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.openrouter_model,
            "messages": messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }

        resp = requests.post(url, headers=headers, json=payload, timeout=60)

        if resp.status_code == 200:
            data = resp.json()
            try:
                return data["choices"][0]["message"]["content"]
            except Exception:
                # fallback if response format is different
                if isinstance(data.get("output"), list) and data["output"]:
                    return data["output"][0].get("content", "")
                elif isinstance(data.get("result"), str):
                    return data["result"]
                else:
                    return json.dumps(data)[:4000]
        else:
            try:
                err = resp.json()
            except Exception:
                err = resp.text
            raise RuntimeError(f"OpenRouter API error {resp.status_code}: {err}")
