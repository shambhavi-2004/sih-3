# utils/graph_utils.py
"""
Basic Graph Utilities
---------------------
Builds a simple topic–comment graph (PyVis + NetworkX).
- Nodes: topics (yellow boxes), comments (colored dots by sentiment).
- Edges: comment_on.
- Insights: basic stats, sentiment distribution, most discussed topic,
  and rule-based actionable steps.
"""
import sys, os

# Add project root (D:\sih\sih_) to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


import networkx as nx
import re

def add_topic_node(G, topic):
    if topic not in G:
        G.add_node(topic, type="topic", color="purple", size=25, label=topic)


def add_clause_node(G, clause_id, clause_text):
    if clause_id not in G:
        G.add_node(
            clause_id,
            type="clause",
            label=clause_text,
            color="orange",
            size=20,
        )


def add_user_node(G, user_group):
    if user_group not in G:
        G.add_node(
            user_group,
            type="stakeholder",
            label=user_group,
            color="blue",
            size=18,
        )


def add_comment_node(G, comment_id, comment_text, sentiment):
    sentiment_colors = {"POSITIVE": "green", "NEGATIVE": "red", "NEUTRAL": "gray"}
    color = sentiment_colors.get(sentiment, "gray")

    # Truncate for readability
    short_text = comment_text if len(comment_text) < 60 else comment_text[:60] + "..."

    G.add_node(
        comment_id,
        type="comment",
        label=short_text,
        full_text=comment_text,
        sentiment=sentiment,
        color=color,
        size=12,
    )


def extract_keywords(text, top_n=5):
    # Very simple keyword extractor (can be swapped with TF-IDF)
    words = re.findall(r"\w+", text.lower())
    stopwords = {"the", "is", "and", "to", "of", "in", "for", "on", "a", "this"}
    freq = {}
    for w in words:
        if w not in stopwords:
            freq[w] = freq.get(w, 0) + 1
    return sorted(freq, key=freq.get, reverse=True)[:top_n]
