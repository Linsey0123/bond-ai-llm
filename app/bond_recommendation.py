import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any
import llm 

DATA = Path(__file__).resolve().parents[1] / "data" / "bonds_sample.csv"

RATING_ORDER = {"AAA":0,"AA":1,"A":2,"BBB":3,"BB":4,"B":5,"CCC":6}

def _heuristic_rank(df: pd.DataFrame, prefs: Dict[str, Any]) -> pd.DataFrame:
    target_dur = float(prefs.get("target_duration", 5.0))
    rating_pref = prefs.get("min_rating", None)
    w_oas = float(prefs.get("w_oas", 0.5))
    w_dur = float(prefs.get("w_duration", 0.3))
    w_rating = float(prefs.get("w_rating", 0.2))

    df = df.copy()
    df["score_oas"] = -df["oas_bps"]
    df["score_dur"] = -abs(df["duration"] - target_dur)
    if rating_pref and rating_pref in RATING_ORDER:
        df["score_rating"] = -abs(df["rating"].map(RATING_ORDER) - RATING_ORDER[rating_pref])
    else:
        df["score_rating"] = 0.0

    df["score"] = w_oas*df["score_oas"] + w_dur*df["score_dur"] + w_rating*df["score_rating"]
    return df.sort_values("score", ascending=False)

def _llm_explain(prefs, candidates: pd.DataFrame):
    schema = {"recommendations":"list","confidence":"float","reasoning":"string"}
    payload = {
        "preferences": prefs,
        "candidates": candidates[["cusip","issuer","rating","sector","duration","oas_bps","price","ytm","score"]].to_dict(orient="records")
    }
    prompt = (
        "You are a bond selection assistant. Given user preferences and scored candidates, "
        "return JSON with keys: recommendations (list of objects with cusip and why), "
        "confidence (0..1), reasoning (brief). "
        "Your explanations must reference actual fields in the candidate rows and not invent numbers. "
        f"Input JSON: {json.dumps(payload)}"
    )
    return llm.call_llm("bond_recommendation", prompt, schema=schema)

def run(preferences: Dict[str, Any] | str, top_k: int = 3, use_llm: bool = True):
    df = pd.read_csv(DATA)
    if isinstance(preferences, str):
        try:
            prefs = json.loads(preferences)
        except Exception:
            prefs = {}
    else:
        prefs = preferences or {}

    ranked = _heuristic_rank(df, prefs)
    top = ranked.head(top_k)

    if use_llm:
        res = _llm_explain(prefs, top)
        if res.get("success") and isinstance(res.get("output"), dict):
            out = res["output"]
            return {
                "success": True,
                "output": {
                    "preferences": prefs,
                    "recommendations": out.get("recommendations", []),
                    "candidates": top.to_dict(orient="records")
                },
                "confidence": out.get("confidence"),
                "reasoning": out.get("reasoning")
            }

    # Fallback explanation
    recs = []
    for _, r in top.iterrows():
        why = f"{r['issuer']} {r['rating']} — OAS {int(r['oas_bps'])}bps, duration {r['duration']:.1f}y near target; score {r['score']:.1f}."
        recs.append({"cusip": r["cusip"], "why": why})
    return {
        "success": True,
        "output": {
            "preferences": prefs,
            "recommendations": recs,
            "candidates": top.to_dict(orient="records")
        },
        "confidence": 0.6,
        "reasoning": "Heuristic ranking by OAS (lower better), duration closeness, rating proximity."
    }
