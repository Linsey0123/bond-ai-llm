from typing import Any, Dict
from nl2sql_llm import run as run_nl2sql
from graph_llm import run as run_graph
from blotter_llm import run as run_blotter
from bond_recommendation import run as run_bond_recommendation
import os
from dotenv import load_dotenv

# Load .env from the app folder so environment variables are available
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

# Registry of callable tools. Each tool implements run(**kwargs) -> dict (unified schema).
TOOLS = {
    "nl2sql": run_nl2sql,
    "graph_analysis": run_graph,
    "blotter_summary": run_blotter,
    "bond_recommendation": run_bond_recommendation,
}

def run_tool(tool_name: str, **kwargs) -> Dict[str, Any]:
    fn = TOOLS.get(tool_name)
    if fn is None:
        return {
            "success": False,
            "output": None,
            "confidence": 0.0,
            "reasoning": "Unknown tool",
            "error": f"Unknown tool: {tool_name}"
        }
    try:
        result = fn(**kwargs)  # tool should already return unified schema
        # Ensure minimal schema
        return {
            "success": bool(result.get("success", True)),
            "output": result.get("output"),
            "confidence": result.get("confidence"),
            "reasoning": result.get("reasoning"),
            "error": result.get("error")
        }
    except Exception as e:
        return {
            "success": False,
            "output": None,
            "confidence": 0.0,
            "reasoning": "Exception while running tool",
            "error": str(e)
        }
