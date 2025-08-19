from fastapi import FastAPI
from pydantic import BaseModel
from app.toolbox import run_tool

app = FastAPI(title="Bond-AI Toolbox API")

class NL2SQLIn(BaseModel):
    query: str
    use_llm: bool = True

class GraphIn(BaseModel):
    issuer: str
    graph: dict | None = None
    use_llm: bool = True

class BlotterIn(BaseModel):
    stats: dict | None = None
    use_llm: bool = True

class RecoIn(BaseModel):
    preferences: dict | None = None
    top_k: int = 3
    use_llm: bool = True

@app.post("/tool/nl2sql")
def nl2sql(inp: NL2SQLIn):
    return run_tool("nl2sql", query=inp.query, use_llm=inp.use_llm)

@app.post("/tool/graph")
def graph_endpoint(inp: GraphIn):
    graph = inp.graph or {}
    return run_tool("graph_analysis", issuer=inp.issuer, graph=graph, use_llm=inp.use_llm)

@app.post("/tool/blotter")
def blotter_endpoint(inp: BlotterIn):
    stats = inp.stats or {}
    return run_tool("blotter_summary", stats=stats, use_llm=inp.use_llm)

@app.post("/tool/bond_recommendation")
def reco_endpoint(inp: RecoIn):
    return run_tool("bond_recommendation", preferences=inp.preferences or {}, top_k=inp.top_k, use_llm=inp.use_llm)
