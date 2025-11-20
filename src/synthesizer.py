# src/synthesizer.py
import os
import json
import requests
from dotenv import load_dotenv

# load .env
load_dotenv()

class Synthesizer:
    """
    Synthesizer: takes a user_question and search_results and returns
    a synthesized answer and list of sources used.
    """

    def __init__(self):
        # OpenRouter config
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_endpoint = os.getenv("OPENROUTER_ENDPOINT", "https://openrouter.ai/api/v1")
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "gpt-4o-mini")
        # tuning params
        self.max_tokens = int(os.getenv("SYNTH_MAX_TOKENS", "700"))
        self.temperature = float(os.getenv("SYNTH_TEMPERATURE", "0.2"))

    def synthesize(self, user_question: str, search_results: list) -> dict:
        """
        Args:
            user_question: original question string
            search_results: list of dicts from search_handler.search(...)
                            expected fields for each result: title, url, snippet (or text)
        Returns:
            dict with keys:
                - 'answer': synthesized text
                - 'sources_used': list of {title, url}
        """
        # build a concise prompt using search results
        messages = self._build_messages(user_question, search_results)

        # choose provider: OpenRouter if key present
        if self.openrouter_key:
            try:
                answer_text = self._call_openrouter(messages)
            except Exception as e:
                raise RuntimeError(f"OpenRouter synthesis failed: {e}")
        else:
            raise RuntimeError("No OpenRouter API key found. Please set OPENROUTER_API_KEY in .env")

        # prepare sources used (take top N search results)
        sources_used = []
        for r in search_results[:10]:
            entry = {}
            if isinstance(r, dict):
                entry['title'] = r.get('title') or r.get('name') or ''
                entry['url'] = r.get('url') or r.get('link') or ''
            else:
                # fallback if search result is a string
                entry['title'] = str(r)[:120]
                entry['url'] = ''
            sources_used.append(entry)

        return {
            'answer': answer_text,
            'sources_used': sources_used
        }

    def _build_messages(self, user_question: str, search_results: list):
        """
        Build chat messages in OpenRouter chat format.
        """
        system_prompt = (
            "You are a helpful research assistant. Use the provided search snippets and citations "
            "to produce a concise, factual answer. When possible, include brief citations or mention "
            "which source (title or url) the information came from. Keep the answer readable and "
            "suitable for a general audience."
        )

        # Concatenate top search snippets (safely)
        snippets = []
        for r in search_results[:6]:
            if isinstance(r, dict):
                title = r.get('title', '')
                url = r.get('url', r.get('link', ''))
                snippet = r.get('snippet', '') or r.get('summary', '') or ''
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

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return messages

    def _call_openrouter(self, messages: list) -> str:
        """
        Call OpenRouter's chat/completions endpoint and return the assistant content string.
        """
        url = self.openrouter_endpoint.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "Content-Type": "application/json"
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
            # defensive checks for variants of response schema
            try:
                # OpenAI-like response
                return data["choices"][0]["message"]["content"]
            except Exception:
                # fallback: sometimes providers put text in 'output' or 'result'
                if isinstance(data.get("output"), list) and data["output"]:
                    return data["output"][0].get("content", "")
                elif isinstance(data.get("result"), str):
                    return data["result"]
                else:
                    # best-effort stringify
                    return json.dumps(data)[:4000]
        else:
            # propagate useful error
            try:
                err = resp.json()
            except Exception:
                err = resp.text
            raise RuntimeError(f"OpenRouter API error {resp.status_code}: {err}")
