import json
import llm  
def summarize_blotter(stats_json: str, use_llm: bool = True):
    if use_llm:
        schema = {"narrative":"string","confidence":"float","key_points":"list","reasoning":"string"}
        prompt = (
            "Write a concise trading desk summary for bond market activity.\n"
            "Return JSON ONLY with keys: narrative, confidence (0..1), key_points (list of strings), reasoning (brief).\n"
            f"Stats JSON: {stats_json}"
        )
        res = llm.call_llm("blotter_summary", prompt, schema)
        if res.get("success") and isinstance(res.get("output"), dict) and res["output"].get("narrative"):
            return res["output"]
    # Fallback
    return {"narrative":"Fallback summary","confidence":0.5,"key_points":["Fallback"],"reasoning":"Template fallback"}

def run(stats: dict | str, use_llm: bool = True):
    stats_json = stats if isinstance(stats, str) else json.dumps(stats)
    out = summarize_blotter(stats_json, use_llm=use_llm)
    return {
        "success": True,
        "output": out,
        "confidence": out.get("confidence"),
        "reasoning": out.get("reasoning")
    }
