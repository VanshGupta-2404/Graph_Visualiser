import sqlite3
import re
from typing import Dict, Any

SQL_GENERATION_PROMPT = """
You are a SQL query generator for a supply chain database.

DATABASE SCHEMA:
CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY,
  name TEXT, region TEXT, country TEXT
);
CREATE TABLE products (
  material_id TEXT PRIMARY KEY,
  description TEXT, category TEXT, unit TEXT
);
CREATE TABLE sales_orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT REFERENCES customers,
  order_date TEXT, status TEXT, total_amount REAL
);
CREATE TABLE order_items (
  item_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  material_id TEXT REFERENCES products,
  quantity REAL, unit_price REAL, net_amount REAL
);
CREATE TABLE deliveries (
  delivery_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  delivery_date TEXT, plant TEXT, status TEXT
);
CREATE TABLE invoices (
  invoice_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  delivery_id TEXT REFERENCES deliveries,
  invoice_date TEXT, amount REAL, status TEXT
);
CREATE TABLE payments (
  payment_id TEXT PRIMARY KEY,
  invoice_id TEXT REFERENCES invoices,
  payment_date TEXT, amount REAL, method TEXT
);
CREATE TABLE journal_entries (
  entry_id TEXT PRIMARY KEY,
  invoice_id TEXT REFERENCES invoices,
  entry_date TEXT, debit_account TEXT,
  credit_account TEXT, amount REAL
);

RULES:
1. Generate ONLY valid SQLite SELECT queries
2. Use ONLY the tables and columns listed above
3. Never use DROP, DELETE, UPDATE, INSERT, or any DDL
4. Always LIMIT results to 50 rows unless asked for counts/aggregations
5. If the question cannot be answered from this schema, reply: CANNOT_ANSWER

ENTITY RELATIONSHIPS:
- SalesOrder → OrderItem (one-to-many via order_id)
- SalesOrder → Delivery (one-to-many via order_id)
- SalesOrder → Invoice (one-to-many via order_id)
- Invoice → Payment (one-to-many via invoice_id)
- Invoice → JournalEntry (one-to-many via invoice_id)
- Delivery → Invoice (via delivery_id)

Question: {question}

Return ONLY the SQL query, nothing else.
"""

def extract_sql(text: str) -> str:
    text = text.strip()
    match = re.search(r"```(?:sql)?(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.replace("`", "").strip()

def run_nl_query(question: str, history: list, groq_client) -> Dict[str, Any]:
    prompt = SQL_GENERATION_PROMPT.format(question=question)
    completion = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "system", "content": prompt}],
        temperature=0.0
    )
    sql_query = extract_sql(completion.choices[0].message.content)
    
    if sql_query == "CANNOT_ANSWER":
        return {"answer": "I cannot answer this question based on the dataset.", "sql": None, "nodes": []}
    
    try:
        conn = sqlite3.connect("data/graph.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql_query)
        rows = cur.fetchall()
        results = [dict(row) for row in rows]
        conn.close()
    except Exception as e:
        return {"answer": f"Error executing query: {str(e)}\n\nSQL: {sql_query}", "sql": sql_query, "nodes": []}

    answer_prompt = f"""
    Based on the user's question and the SQL results, provide a clear, concise plain English answer.
    Question: {question}
    SQL Question used: {sql_query}
    Results: {results}
    """
    answer_completion = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "system", "content": answer_prompt}],
        temperature=0.3
    )
    english_answer = answer_completion.choices[0].message.content.strip()

    extracted_nodes = set()
    for row in rows:
        for val in row:
            if isinstance(val, str) and ('_' in val or val.startswith('CUST') or val.startswith('MAT') or val.startswith('ORD')):
                extracted_nodes.add(val)
                
    return {
        "answer": english_answer,
        "sql": sql_query,
        "nodes": list(extracted_nodes)
    }
