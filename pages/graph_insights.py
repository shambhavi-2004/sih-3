# pages/graph_insights.py

import sys, os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print("DEBUG sys.path:", sys.path[:5])

import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network

from utils.graph_modeling import (
    build_graph_from_df,
    detect_communities,
    summarize_community,
)

# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------
st.set_page_config(page_title="Graph Insights", layout="wide")
st.title("Graph Insights Dashboard")


st.markdown("""
### What are Communities?
In this analysis, a **community** represents a group of comments, topics, clauses, and stakeholders that are **closely connected in the discussion graph**.  
They form naturally when many comments refer to similar issues, stakeholders, or clauses, creating clusters of related feedback.  

- Each community highlights **consensus or disagreement** around a specific topic or clause.  
- Sentiment distribution shows whether the group is supportive, critical, neutral, or polarized.  
- Stakeholder perspectives break down how different groups (e.g., NGOs, Citizens, Lawyers) are reacting.  
- Representative comments provide concrete examples from participants.  

This helps policy analysts quickly see **where agreement exists**, **where conflicts are emerging**, and **which stakeholders are driving specific perspectives**.
""")

# ---------------------------------------------------
# Load Data
# ---------------------------------------------------
df = pd.read_csv("data/comments1.csv")

# ---------------------------------------------------
# Build Graph
# ---------------------------------------------------
G = build_graph_from_df(df)

# ---------------------------------------------------
# Detect Communities
# ---------------------------------------------------
communities = detect_communities(G)

# ---------------------------------------------------
# Graph Visualization
# ---------------------------------------------------
st.subheader("Interactive Graph Visualization")

# Setup PyVis
net = Network(height="700px", width="100%", bgcolor="#ffffff", font_color="black")
net.force_atlas_2based()

# Define colors by sentiment
sentiment_colors = {
    "POSITIVE": "green",
    "NEGATIVE": "red",
    "NEUTRAL": "gray",
}

# Add nodes with proper formatting
for node, data in G.nodes(data=True):
    ntype = data.get("type", "comment")

    if ntype == "comment":
        sentiment_info = data.get("sentiment", ("NEUTRAL", 0.0))

        if isinstance(sentiment_info, tuple):
            sent, score = sentiment_info
        else:
            sent, score = sentiment_info, 0.0

        color = sentiment_colors.get(sent, "gray")
        # hover_text = (
        #     f"<b>Comment:</b> {data.get('full_text', '')[:120]}...<br>"
        #     f"<b>Sentiment:</b> {sent} ({score:.2f})"
        # )
        #
        # net.add_node(
        #     node,
        #     label=node,
        #     title=hover_text,
        #     color=color,
        #     shape="dot",
        #     size=12,
        # )
        hover_text = (

            f"Comment: {data.get('full_text', '')[:120]}..."
            f"Sentiment: {sent} ({score:.2f})"

        )

        net.add_node(
            node,
            label=node,
            title=hover_text,  # 👈 important, PyVis renders this as HTML
            color=color
        )

    elif ntype == "topic":
        net.add_node(
            node,
            label=node,
            title=f"Topic: {node}",
            color="blue",
            shape="ellipse",
            size=18,
        )

    elif ntype == "clause":
        label = data.get("label", node)
        net.add_node(
            node,
            label=label,
            title=f"Clause: {label}",
            color="orange",
            shape="box",
            size=18,
        )

    elif ntype == "stakeholder":
        net.add_node(
            node,
            label=node,
            title=f"Stakeholder: {node}",
            color="purple",
            shape="diamond",
            size=16,
        )

# Add edges
for source, target in G.edges():
    net.add_edge(source, target, color="lightgray")

# Render directly in Streamlit
html_content = net.generate_html()
st.components.v1.html(html_content, height=750, scrolling=True)

# ---------------------------------------------------
# Community Insights
# ---------------------------------------------------
st.subheader("Detailed Community Insights")

for idx, comm in enumerate(communities, 1):
    summary = summarize_community(G, comm, df)

    st.markdown(f"### Community {idx}")

    st.markdown(f"**Topics:** {', '.join(summary['topics']) or 'None'}")
    st.markdown(f"**Clauses:** {', '.join(summary['clauses']) or 'None'}")
    st.markdown(f"**Stakeholders:** {', '.join(summary['stakeholders'].keys()) or 'None'}")

    st.markdown("**Sentiment Distribution:**")
    st.json(summary["sentiments"])

    st.markdown(f"**Top Keywords:** {', '.join(summary['keywords'][:5]) or 'None'}")

    st.markdown("**Representative Comments:**")
    for c in summary["comments"]:
        st.markdown(f"- {c[:200]}...")

    st.markdown(f"**Interpretation:** {summary['interpretation']}")
    st.markdown("---")

# ---------------------------------------------------
# Legend
# ---------------------------------------------------
st.info(
    """
**Legend**
- Green: Positive  
- Red: Negative  
- Gray: Neutral  
- Blue: Topic  
- Orange: Clause  
- Purple: Stakeholder
"""
)
