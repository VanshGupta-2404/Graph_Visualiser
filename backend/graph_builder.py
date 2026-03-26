import networkx as nx
import sqlite3
import json

def build_graph(db_path: str) -> nx.DiGraph:
    G = nx.DiGraph()
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Add nodes with metadata
    for row in cur.execute("SELECT order_id, customer_id, status FROM sales_orders"):
        G.add_node(row[0], type="SalesOrder", customer=row[1], status=row[2])

    for row in cur.execute("SELECT delivery_id, order_id, plant FROM deliveries"):
        G.add_node(row[0], type="Delivery", plant=row[2])
        G.add_edge(row[1], row[0], relation="HAS_DELIVERY")

    for row in cur.execute("SELECT invoice_id, order_id, delivery_id FROM invoices"):
        G.add_node(row[0], type="Invoice")
        if row[1]:
            G.add_edge(row[1], row[0], relation="HAS_INVOICE")
        if row[2]:
            G.add_edge(row[2], row[0], relation="BILLED_VIA")

    for row in cur.execute("SELECT payment_id, invoice_id FROM payments"):
        G.add_node(row[0], type="Payment")
        if row[1]:
            G.add_edge(row[1], row[0], relation="PAID_BY")

    # Add customers and products
    for row in cur.execute("SELECT customer_id, name, region FROM customers"):
        G.add_node(row[0], type="Customer", name=row[1], region=row[2])

    for row in cur.execute("SELECT material_id, description, category FROM products"):
        G.add_node(row[0], type="Product", description=row[1], category=row[2])

    for row in cur.execute("SELECT item_id, order_id, material_id FROM order_items"):
        G.add_node(row[0], type="OrderItem")
        if row[1]:
            G.add_edge(row[1], row[0], relation="CONTAINS_ITEM")
        if row[2]:
            G.add_edge(row[0], row[2], relation="IS_PRODUCT")

    conn.close()
    return G

def graph_to_json(G: nx.DiGraph) -> dict:
    """Export for D3/Cytoscape frontend"""
    return {
        "nodes": [
            {"data": {"id": n, **dict(G.nodes[n])}}
            for n in G.nodes
        ],
        "edges": [
            {"data": {"source": u, "target": v, **dict(G.edges[u, v])}}
            for u, v in G.edges
        ]
    }
