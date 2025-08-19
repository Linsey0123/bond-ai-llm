# Bond-AI (LLM + Toolbox)

End-to-end demo for **bond market AI** with:
- ✅ **LLM wrapper** (OpenAI) returning JSON with `confidence` & `reasoning`
- ✅ **Toolbox layer** to route requests to tools with a unified schema
- ✅ Tools: **NL→SQL**, **Graph Insights**, **Blotter Narrative**, **Bond Recommendation**
- ✅ **Streamlit UI** and **FastAPI** API
- ✅ **Sample datasets** for instant demos
- ✅ **Fallbacks** to deterministic logic when the LLM is unavailable

## Quick start

### 1) Install
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2) (Optional) LLM config
Create `.env` or export env vars:
```ini
OPENAI_API_KEY=sk-xxxx
LLM_MODEL=gpt-4o-mini
```
Without a key, tools fall back to the deterministic paths.

### 3) Run the UI
```bash
make ui
```
Open http://localhost:8501

### 4) Run the API (optional)
```bash
make api
```
Browse http://localhost:8000/docs

---

## Repo structure

```
app/
  llm.py              # OpenAI wrapper: call_llm(task, prompt, schema) -> {success, output, confidence, reasoning, raw}
  toolbox.py          # 🔑 Registry + dispatcher: run_tool(tool_name, **kwargs) -> unified schema

  nl2sql_llm.py       # Tool: Natural-language → SQL (run(query, use_llm=True))
  graph_llm.py        # Tool: Graph insights (run(issuer, graph, use_llm=True))
  blotter_llm.py      # Tool: Blotter narrative (run(stats, use_llm=True))
  bond_recommendation.py # Tool: Recommend bonds from sample set using heuristics + LLM explanations

  api.py              # FastAPI routes (tool endpoints use toolbox.run_tool)
  ui.py               # Streamlit UI (panels for each tool + a Toolbox tab)

data/
  bonds_sample.csv
  graph_sample.json
  blotter_stats_sample.json

Makefile             # ui/api targets
requirements.txt     # deps
.env.template        # example LLM env vars
```

## Unified tool return schema
All tools return:
```json
{
  "success": true,
  "output": { /* tool-specific JSON */ },
  "confidence": 0.87,
  "reasoning": "Short justification",
  "error": null
}
```

## Samples
- `data/bonds_sample.csv` — toy universe
- `data/graph_sample.json` — issuer graph payload
- `data/blotter_stats_sample.json` — daily stats payload

## Extend the toolbox
Add new capability (e.g., `risk_summary`):
1) Create `app/risk_summary.py` with `run(**kwargs)` returning the unified schema.
2) Register it in `app/toolbox.py`:
```python
from app import risk_summary
TOOLS["risk_summary"] = risk_summary.run
```
3) (Optional) Expose via `api.py` and `ui.py`.
