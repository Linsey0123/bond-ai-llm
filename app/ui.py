import streamlit as st
import os, json
from nl2sql_llm import run as run_nl2sql
from graph_llm import run as run_graph
from blotter_llm import run as run_blotter
from bond_recommendation import run as run_bond_recommendation
from toolbox import run_tool

st.set_page_config(page_title="Bond-AI (LLM + Toolbox)", layout="wide")
st.title("Bond-AI (LLM + Toolbox)")

st.caption("Set OPENAI_API_KEY and LLM_MODEL in your environment for LLM mode. Without them, tools fall back to deterministic logic.")

st.header("Natural Language → SQL")
q = st.text_input("Ask a bond query", "IG 3–7y with OAS > 150, sort by most liquid")
if st.button("Run NL→SQL"):
    res = run_nl2sql(query=q, use_llm=True)
    st.json(res)

st.header("Graph Insights")
colG1, colG2 = st.columns([1,1])
with colG1:
    issuer = st.text_input("Issuer", "ACME Corp")
with colG2:
    st.caption("Tip: Use the sample button for instant demo.")
    if st.button("Load Sample Graph JSON"):
        st.session_state['graph_json'] = open(os.path.join('data','graph_sample.json')).read()
graph_json = st.text_area("Graph JSON", st.session_state.get('graph_json', "{}"), height=200)
if st.button("Analyze Graph"):
    res = run_graph(issuer=issuer, graph=graph_json, use_llm=True)
    st.json(res)

st.header("Blotter Narrative")
st.caption("Tip: Use the sample button for instant demo.")
if st.button("Load Sample Blotter Stats JSON"):
    st.session_state['stats_json'] = open(os.path.join('data','blotter_stats_sample.json')).read()
stats_json = st.text_area("Stats JSON", st.session_state.get('stats_json', "{}"), height=200)
if st.button("Summarize Blotter"):
    res = run_blotter(stats=stats_json, use_llm=True)
    st.json(res)

st.header("🎯 Bond Recommendation")
st.caption("Provide preferences as JSON, or use a preset below.")
default_prefs = '{"min_rating":"A","target_duration":5,"w_oas":0.5,"w_duration":0.3,"w_rating":0.2}'
prefs = st.text_area("Preferences JSON", st.session_state.get('reco_prefs', default_prefs))
colR1, colR2 = st.columns(2)
with colR1:
    if st.button("Load A/5y Preset"):
        st.session_state['reco_prefs'] = default_prefs
        prefs = st.session_state['reco_prefs']
with colR2:
    topk = st.number_input("Top K", min_value=1, max_value=10, value=3, step=1)
if st.button("Run Recommendation"):
    res = run_tool("bond_recommendation", preferences=prefs, top_k=topk, use_llm=True)
    st.json(res)
