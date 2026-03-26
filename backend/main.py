import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3, json
from groq import Groq
from graph_builder import build_graph, graph_to_json
from guardrails import is_on_topic, OFF_TOPIC_RESPONSE
from query_engine import run_nl_query

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_headers=["*"], allow_methods=["*"])

groq_key = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_KEY")
groq_client = Groq(api_key=groq_key) if groq_key != "YOUR_GROQ_KEY" else None

try:
    graph = build_graph("data/graph.db")
    graph_json = graph_to_json(graph)
except Exception as e:
    print(f"Warning: Could not build graph: {e}")
    graph = None
    graph_json = {"nodes": [], "edges": []}

class QueryRequest(BaseModel):
    message: str
    history: list = []

@app.get("/graph")
def get_graph():
    """Returns graph nodes + edges for frontend visualization"""
    return graph_json

@app.post("/query")
def query(req: QueryRequest):
    if not groq_client:
        return {"answer": "Groq API key not configured.", "sql": None, "nodes": []}
    
    if not is_on_topic(req.message):
        return {"answer": OFF_TOPIC_RESPONSE, "sql": None, "nodes": []}
    
    result = run_nl_query(
        question=req.message,
        history=req.history,
        groq_client=groq_client
    )
    return result

@app.get("/node/{node_id}")
def get_node(node_id: str):
    """Returns node metadata + neighbors for expand interaction"""
    if not graph or node_id not in graph:
        return {"error": "Not found"}
    neighbors = list(graph.neighbors(node_id))
    return {
        "node": dict(graph.nodes[node_id]),
        "neighbors": [
            {"id": n, **dict(graph.nodes[n]), "relation": graph.edges[node_id, n].get("relation")}
            for n in neighbors if n in graph.nodes
        ]
    }
