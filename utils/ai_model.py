from transformers import pipeline, AutoModelForSeq2SeqLM
import streamlit as st

# Cache the HuggingFace pipelines for performance
@st.cache_resource
def load_sentiment_model():
    return pipeline(
        "sentiment-analysis",
        model="cardiffnlp/twitter-roberta-base-sentiment",
        framework="pt"   # 👈 force PyTorch
    )

@st.cache_resource
def load_summarization_model():
    return pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6",
        tokenizer="sshleifer/distilbart-cnn-12-6",
        framework="pt"
    )

def get_sentiment(text: str):
    sentiment_classifier = load_sentiment_model()
    result = sentiment_classifier(text)[0]

    label_mapping = {
        "LABEL_0": "NEGATIVE",
        "LABEL_1": "NEUTRAL",
        "LABEL_2": "POSITIVE"
    }
    label = label_mapping.get(result["label"], "UNKNOWN")
    score = result["score"]

    return label, score

# --- Summarization ---
def get_summary(text: str):
    summarizer = load_summarization_model()

    if len(text.split()) > 20:
        summary = summarizer(
            text,
            max_new_tokens=80,  # ✅ use new API
            min_length=25,
            num_beams=4,
            do_sample=False
        )[0]["summary_text"]
        return summary
    return "Not enough text to generate a summary."