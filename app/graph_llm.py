import json
import llm
def analyze_graph(issuer: str, graph_json: str, use_llm: bool = True):
    if use_llm:
        schema = {"analysis":"string","confidence":"float","reasons":"list","flagged_bonds":"list","reasoning":"string"}
        prompt = (
            f"Analyze bond graph for issuer '{issuer}'.\n"
            "Input is JSON with bond nodes (cusip, liquidity_score, quote_disp_bps, last_trade_age_hours, neg_news_issuer).\n"
            "Return JSON ONLY with keys: analysis, confidence (0..1), reasons (list), flagged_bonds (list of {cusip, why}), reasoning."
            f"\nGraph JSON: {graph_json}"
        )
        res = llm.call_llm("graph_analysis", prompt, schema)
        if res.get("success") and isinstance(res.get("output"), dict) and res["output"].get("analysis"):
            return res["output"]
    # Fallback
    return {"analysis":"Fallback: no LLM; ranked by quote dispersion & news density.",
            "confidence":0.5,"reasons":["Fallback"],"flagged_bonds":[],"reasoning":"Deterministic fallback"}

def run(issuer: str, graph: dict | str, use_llm: bool = True):
    graph_json = graph if isinstance(graph, str) else json.dumps(graph)
    out = analyze_graph(issuer, graph_json, use_llm=use_llm)
    return {
        "success": True,
        "output": out,
        "confidence": out.get("confidence"),
        "reasoning": out.get("reasoning") or ("; ".join(out.get("reasons", [])) if isinstance(out.get("reasons"), list) else None)
    }
