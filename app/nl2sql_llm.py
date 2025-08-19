import re
import llm

def parse_nl_query(question: str, use_llm: bool = True):
    if use_llm:
        schema = {"sql":"string","confidence":"float","reasoning":"string"}
        prompt = (
            "You translate natural-language bond screens to SQL for a DuckDB table named 'bonds'.\n"
            "Return JSON ONLY with keys: sql, confidence (0..1), reasoning.\n"
            "Rules:\n"
            "- If duration range is used, implement as duration BETWEEN lo AND hi.\n"
            "- If rating bucket IG is mentioned, map to ('AAA','AA','A','BBB'); HY -> ('BB','B','CCC').\n"
            f"Question: {question}"
        )
        res = llm.call_llm("nl2sql", prompt, schema)
        # If LLM fails or does not return a valid SQL, fallback is used
        if res.get("success") and isinstance(res.get("output"), dict) and res["output"].get("sql"):
            return res["output"]
        # If LLM is not available, or output is missing/invalid, fallback below is triggered
    # Fallback simple regex
    sql = "SELECT * FROM bonds"
    where = []
    if re.search(r"\bAA\b", question):
        where.append("rating='AA'")
    m = re.search(r"duration\s*>\s*(\d+)", question, re.I)
    if m:
        where.append(f"duration > {m.group(1)}")
    if where:
        sql += " WHERE " + " AND ".join(where)
    return {"sql": sql, "confidence":0.5, "reasoning":"Fallback regex"}

def run(query: str, use_llm: bool = True):
    out = parse_nl_query(query, use_llm=use_llm)
    return {
        "success": True,
        "output": out,
        "confidence": out.get("confidence"),
        "reasoning": out.get("reasoning")
    }
