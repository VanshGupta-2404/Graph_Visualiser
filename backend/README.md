# Project Dodge Backend

FastAPI application that handles:
- Ingestion of dummy data to SQLite Database (`graph.db`)
- Building relational network graphs using NetworkX
- NLP query engine leveraging Groq API (`llama3-70b-8192`) and executing SQL queries.

## Setup
1. `pip install -r requirements.txt`
2. `export GROQ_API_KEY=your_key_here`
3. `python ingest.py`
4. `uvicorn main:app --reload --port 8000`
