import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
from .graph_utils import (
    add_topic_node,
    add_clause_node,
    add_user_node,
    add_comment_node,
    extract_keywords,
)
from .ai_model import get_sentiment,get_summary


def build_graph_from_df(df):
    G = nx.Graph()

    for i, row in df.iterrows():
        comment_id = f"c{i}"
        topic = row["topic"]
        clause_id = f"Clause_{row['clause_id']}"
        clause_text = row["clause_text"]
        user_group = row.get("user_group", "General")
        comment_text = row["comment_text"]

        # Sentiment prediction on the fly
        sentiment = get_sentiment(comment_text)  # e.g. ("NEGATIVE", 0.91)

        # Add nodes
        add_topic_node(G, topic)
        add_clause_node(G, clause_id, clause_text)
        add_user_node(G, user_group)
        add_comment_node(G, comment_id, comment_text, sentiment)

        # Add edges
        G.add_edge(comment_id, topic)
        G.add_edge(comment_id, clause_id)
        G.add_edge(comment_id, user_group)

    return G


def detect_communities(G):
    communities = list(greedy_modularity_communities(G))
    return [list(c) for c in communities]


# def summarize_community(G, community_nodes, df):
#     topics = [n for n in community_nodes if G.nodes[n].get("type") == "topic"]
#     clauses = [n for n in community_nodes if G.nodes[n].get("type") == "clause"]
#     stakeholders = [n for n in community_nodes if G.nodes[n].get("type") == "stakeholder"]
#     comments = [n for n in community_nodes if G.nodes[n].get("type") == "comment"]
#
#     # Sentiment distribution (label only, but we can keep avg score if needed)
#     sentiments = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
#     sentiment_scores = {"POSITIVE": [], "NEGATIVE": [], "NEUTRAL": []}
#
#     for c in comments:
#         sentiment_info = G.nodes[c].get("sentiment", ("NEUTRAL", 0.0))
#         if isinstance(sentiment_info, tuple):
#             sent, score = sentiment_info
#         else:
#             sent, score = sentiment_info, 0.0
#         sentiments[sent] += 1
#         sentiment_scores[sent].append(score)
#
#     # Stakeholder perspective
#     stakeholder_summary = {}
#     for s in stakeholders:
#         stakeholder_summary[s] = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
#         for c in G.neighbors(s):
#             if G.nodes[c].get("type") == "comment":
#                 sentiment_info = G.nodes[c].get("sentiment", ("NEUTRAL", 0.0))
#                 if isinstance(sentiment_info, tuple):
#                     sent, score = sentiment_info
#                 else:
#                     sent, score = sentiment_info, 0.0
#                 stakeholder_summary[s][sent] += 1
#
#     # Keywords
#     all_text = " ".join([G.nodes[c]["full_text"] for c in comments])
#     keywords = extract_keywords(all_text)
#
#     # Representative comments
#     rep_comments = [G.nodes[c]["full_text"] for c in comments[:2]]
#
#     # Interpretation
#     total = sum(sentiments.values())
#     interpretation = "Mixed opinions."
#     if total > 0:
#         pos = sentiments.get("POSITIVE", 0) / total
#         neg = sentiments.get("NEGATIVE", 0) / total
#         if pos > 0.7:
#             interpretation = "Broad support from stakeholders."
#         elif neg > 0.7:
#             interpretation = "Broad criticism from stakeholders."
#         else:
#             interpretation = "Polarized opinions across stakeholders."
#
#     return {
#         "topics": topics,
#         "clauses": [G.nodes[c]["label"] for c in clauses],
#         "stakeholders": stakeholder_summary,
#         "sentiments": sentiments,
#         "sentiment_scores": sentiment_scores,  # keep scores if you want to avg later
#         "keywords": keywords,
#         "comments": rep_comments,
#         "interpretation": interpretation,
#     }


def summarize_community(G, community_nodes, df):
    topics = [n for n in community_nodes if G.nodes[n].get("type") == "topic"]
    clauses = [n for n in community_nodes if G.nodes[n].get("type") == "clause"]
    stakeholders = [n for n in community_nodes if G.nodes[n].get("type") == "stakeholder"]
    comments = [n for n in community_nodes if G.nodes[n].get("type") == "comment"]

    # --- Sentiment distribution (aggregate) ---
    sentiments = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
    for c in comments:
        s_raw = G.nodes[c].get("sentiment", ("NEUTRAL", 1.0))
        s = s_raw[0] if isinstance(s_raw, tuple) else s_raw
        sentiments[s] += 1

    # --- Stakeholder perspective ---
    stakeholder_summary = {}
    stakeholder_texts = []
    for s in stakeholders:
        stakeholder_summary[s] = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
        for c in G.neighbors(s):
            if G.nodes[c].get("type") == "comment":
                sent_raw = G.nodes[c].get("sentiment", ("NEUTRAL", 1.0))
                sent = sent_raw[0] if isinstance(sent_raw, tuple) else sent_raw
                stakeholder_summary[s][sent] += 1

        # Turn into textual summary
        total = sum(stakeholder_summary[s].values())
        if total > 0:
            pos = stakeholder_summary[s]["POSITIVE"]
            neg = stakeholder_summary[s]["NEGATIVE"]
            neu = stakeholder_summary[s]["NEUTRAL"]
            # Majority stance
            if pos >= neg and pos >= neu:
                stance = "mostly supportive"
            elif neg >= pos and neg >= neu:
                stance = "largely critical"
            elif neu >= pos and neu >= neg:
                stance = "mostly neutral"
            else:
                stance = "mixed views"
            stakeholder_texts.append(
                f"{s} are {stance} ({pos} positive, {neg} negative, {neu} neutral)."
            )

    # --- Keywords ---
    all_text = " ".join([G.nodes[c]["full_text"] for c in comments])
    keywords = extract_keywords(all_text)

    # --- Representative comments ---
    rep_comments = [G.nodes[c]["full_text"] for c in comments[:3]]

    # --- Final interpretation ---
    interpretation_lines = []
    interpretation_lines.append("Community Analysis Report:")
    interpretation_lines.append(
        f"- Topics: {', '.join(topics) if topics else 'None'}"
    )
    interpretation_lines.append(
        f"- Clauses: {', '.join([G.nodes[c]['label'] for c in clauses]) if clauses else 'None'}"
    )
    interpretation_lines.append(f"- Overall Sentiment: {sentiments}")

    if stakeholders:
        interpretation_lines.append("- Stakeholder Perspectives (detailed breakdown):")
        for group, counts in stakeholder_summary.items():
            total = sum(counts.values())
            if total > 0:
                pos_pct = round(100 * counts["POSITIVE"] / total, 1)
                neg_pct = round(100 * counts["NEGATIVE"] / total, 1)
                neu_pct = round(100 * counts["NEUTRAL"] / total, 1)
                interpretation_lines.append(
                    f"   • {group}: {counts['POSITIVE']} positive ({pos_pct}%), "
                    f"{counts['NEGATIVE']} negative ({neg_pct}%), "
                    f"{counts['NEUTRAL']} neutral ({neu_pct}%)."
                )
        # Add textual roll-up summary
        interpretation_lines.append("\nSummary by Stakeholder:")
        for text in stakeholder_texts:
            interpretation_lines.append("   " + text)
    else:
        interpretation_lines.append("- No stakeholder data available.")

    interpretation = "\n".join(interpretation_lines)

    return {
        "topics": topics,
        "clauses": [G.nodes[c]["label"] for c in clauses],
        "stakeholders": stakeholder_summary,
        "sentiments": sentiments,
        "keywords": keywords,
        "comments": rep_comments,
        "interpretation": interpretation,
    }
