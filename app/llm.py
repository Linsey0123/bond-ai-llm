import os
import json
from typing import Optional, Dict, Any
from openai import OpenAI

# Single place to manage OpenAI calls + return shape
_client: Optional[OpenAI] = None

def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client

def call_llm(task: str, prompt: str, schema: Dict[str, Any] | None = None, model: Optional[str] = None) -> Dict[str, Any]:
    """Generic LLM caller returning structured output with confidence + reasoning.
    Returns:
    {
      success: bool,
      output: dict|str,
      confidence: float|None,
      reasoning: str|None,
      raw: str|None,
      error: str|None
    }
    """
    model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
    try:
        client = _get_client()
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": f"You are a helpful assistant for task '{task}'. Always return pure JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )
        text = resp.choices[0].message.content.strip()
        try:
            parsed = json.loads(text)
        except Exception:
            parsed = {"raw": text}
        return {
            "success": True,
            "output": parsed,
            "confidence": parsed.get("confidence"),
            "reasoning": parsed.get("reasoning"),
            "raw": text,
            "error": None
        }
    except Exception as e:
        return {"success": False, "output": None, "confidence": None, "reasoning": None, "raw": None, "error": str(e)}
