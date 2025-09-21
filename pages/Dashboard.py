import sys, os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print("DEBUG sys.path:", sys.path[:5])



import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud
from datetime import datetime
from utils.ai_model import get_sentiment,get_summary
import numpy as np

# --- Page Configuration ---
st.set_page_config(
    page_title="Feedback Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- Helper Functions & Styling ---

def create_wordcloud(text, colormap='viridis'):
    """Generates a WordCloud with a programmatically created oval shape."""
    if not text or not text.strip():
        return None
    
    x, y = np.ogrid[:600, :600]
    mask = (x - 300) ** 2 + (y - 300) ** 2 > 280 ** 2
    mask = 255 * mask.astype(int)
    
    wc = WordCloud(
        mask=mask,
        background_color="rgba(255, 255, 255, 0)",
        mode="RGBA",
        colormap=colormap,
        min_font_size=10
    ).generate(text)
    return wc.to_array()

# --- Model Functions ---

# def get_sentiment(comment):
#     """Simulates sentiment analysis based on keywords."""
#     comment_lower = comment.lower()
#     positive_words = ["excellent", "good", "love", "amazing", "great", "ok", "useful", "straightforward"]
#     negative_words = ["bad", "disappointed", "issue", "obsolete", "disaster", "complex", "confusing", "behind schedule", "joke"]
#
#     if any(word in comment_lower for word in positive_words):
#         return ('POSITIVE', 0.95)
#     elif any(word in comment_lower for word in negative_words):
#         return ('NEGATIVE', 0.88)
#     else:
#         return ('NEUTRAL', 0.6)

# def get_summary(comment):
#     """Generates an interpretive summary based on keywords."""
#     comment_lower = comment.lower()
#     topic_keywords = {
#         "payment": "The user's feedback is related to the online fee and payment services.",
#         "fee": "The user is commenting on the structure and transparency of fees.",
#         "policy": "This comment pertains to the proposed tax policy and its potential impact.",
#         "login": "The user is providing feedback on the platform's login and access process.",
#         "infrastructure": "The feedback addresses the public infrastructure project's timeline and effects.",
#         "e-filing": "The user is commenting on the functionality of the annual e-filing status checker.",
#         "maintenance": "This is a factual report regarding a scheduled system maintenance window.",
#         "regulations": "The user's feedback is about the enforcement and clarity of environmental regulations."
#     }
#     for key, summary_template in topic_keywords.items():
#         if key in comment_lower:
#             return summary_template
#     return "The user provides general feedback on the platform's usability."

# --- Data Loading and Analysis ---
@st.cache_data(show_spinner="Analyzing public comments...")
def load_and_process_data():
    """Generates a sample DataFrame and then analyzes it."""
    data = {
        'timestamp': [
            (datetime(2025, 9, 16, 18, 40, 32)), (datetime(2025, 9, 15, 18, 38, 33)),
            (datetime(2025, 9, 14, 18, 36, 2)), (datetime(2025, 9, 13, 18, 35, 39)),
            (datetime(2025, 9, 12, 18, 22, 5)), (datetime(2025, 9, 11, 18, 21, 36)),
            (datetime(2025, 9, 10, 17, 52, 5)), (datetime(2025, 9, 9, 0, 15, 3)),
            (datetime(2025, 9, 8, 23, 48, 8)), (datetime(2025, 9, 7, 23, 40, 0)),
        ],
        'topic': [
            'Proposed Tax Policy', 'Online Fee and Payment Services', 'Proposed Tax Policy',
            'Public Infrastructure Project', 'Online Fee and Payment Services', 'Check Annual E-filing Status',
            'Proposed Tax Policy', 'Environmental Regulations', 'System Maintenance', 'Login Process',
        ],
        'comment_text': [
            'The new tax policy is a good step forward, but the documentation is a bit sparse.',
            'The payment portal is excellent and very fast. A huge improvement on the old system!',
            'The infrastructure project seems to be behind schedule, causing significant traffic issues.',
            'The online fee structure is a bit of a disaster. It is not transparent and the final costs are confusing.',
            'I find the annual e-filing status checker to be very useful and straightforward. Great work.',
            'The fee and payment system is far too complex and needs a complete redesign for better usability.',
            'Its very obsolete. The entire process feels outdated compared to private sector equivalents.',
            'The proposed tax policy changes are excellent and will benefit small businesses immensely.',
            'The environmental regulations are a bad joke; they lack any real enforcement measures.',
            'The system was down for scheduled maintenance from 2 PM to 3 PM.',
        ]
    }
    df = pd.DataFrame(data)
    
    sentiments = [get_sentiment(comment) for comment in df['comment_text']]
    df['sentiment_label'] = [s[0] for s in sentiments]
    df['Summary'] = df['comment_text'].apply(get_summary)
    df.rename(columns={'comment_text': 'Comment'}, inplace=True)
    return df



st.markdown("""
<style>
.high-impact-card {
    background-color: #fef1f1;
    border-left: 5px solid #e74c3c;
    padding: 10px;
    border-radius: 5px;
    margin-bottom: 15px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    min-height: 100px; /* force consistent height */
}
.comment-text {
    font-size: 16px;
    color: #333333;
}
</style>
""", unsafe_allow_html=True)

def render_high_impact_card(comment_data):
    st.markdown(f"""
    <div class="high-impact-card">
        <details>
            <summary><strong>Topic:</strong> {comment_data['topic']} - {comment_data['Comment'][:70]}...</summary>
            <div style="margin-top:10px;">
                <p><strong>Full Comment:</strong></p>
                <div style="background-color:#f0f0f0; padding:10px; border-radius:5px;">{comment_data['Comment']}</div>
                <br>
                <p><strong>Automated Summary:</strong></p>
                <div style="background-color:#eafbea; padding:10px; border-radius:5px;">{comment_data['Summary']}</div>
                <p><strong>Timestamp:</strong> <code>{comment_data['timestamp']}</code></p>
            </div>
        </details>
    </div>
    """, unsafe_allow_html=True)


        # You can add more details here if needed
        # st.markdown(f"**Sentiment Score:** `{comment_data['sentiment_score']:.2f}`")


st.markdown(
    """
    <style>
    .title-banner {
        background-color: #0047AB; /* A strong, deep blue */
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
        font-family: 'Arial', sans-serif;
    }
    .title-text {
        font-size: 2.5em; /* Larger font size for prominence */
        font-weight: bold;
    }
    </style>
    <div class="title-banner">
        <h1 class="title-text">E-Consultation Feedback Dashboard</h1>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Main Application ---
# st.title("E-Consultation Feedback Dashboard")

df_comments = load_and_process_data()
sentiment_colors = {'POSITIVE': '#00ab41', 'NEUTRAL': '#0096C7', 'NEGATIVE': '#ff2c2c'}

# --- GLOBAL DATE FILTER (MOVED TO THE TOP) ---
# Create a container for the filters to keep them organized
st.markdown("""
    <style>
        div[data-baseweb="input"] > div {
            border: 2px solid #0047AB !important;  /* Blue border */
            border-radius: 6px;                    /* Keep corners nice */
            box-shadow: none !important;           /* Remove extra shadow */
        }
        div[data-baseweb="input"] > div:focus-within {
            border: 2px solid #1e6bd6 !important;  /* Darker blue on focus */
        }
    </style>
""", unsafe_allow_html=True)

with st.container(border=True):
    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        st.markdown("Filter Dashboard by Date")
        min_date = df_comments['timestamp'].min().date()
        max_date = df_comments['timestamp'].max().date()
        date_range = st.date_input(
            "Filter by Date Range:",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="YYYY-MM-DD",
            label_visibility="collapsed"
        )
    with filter_col2:
        st.markdown("Search Comments or Topics")
        search_query = st.text_input("Search comments or topics:", "", label_visibility="collapsed")
    


# --- Apply the filter to create a new dataframe that the whole app will use ---
if len(date_range) == 2:
    start_date, end_date = date_range
    mask = (df_comments['timestamp'].dt.date >= start_date) & (df_comments['timestamp'].dt.date <= end_date)
    filtered_df = df_comments.loc[mask]
else:
    filtered_df = df_comments.copy()
if search_query:
    search_mask = (filtered_df['Comment'].str.contains(search_query, case=False, na=False)) | \
                  (filtered_df['topic'].str.contains(search_query, case=False, na=False))
    filtered_df = filtered_df.loc[search_mask].copy()

st.markdown("")


# --- Interactive Detailed Comments View (NOW USES filtered_df) ---
# st.subheader("Detailed Comments")

# NOTE: If the filtered dataframe is empty, show a message
if filtered_df.empty:
    st.warning("No comments found in the selected date range.")
else:
    positive_df = filtered_df[filtered_df['sentiment_label'] == 'POSITIVE']
    neutral_df = filtered_df[filtered_df['sentiment_label'] == 'NEUTRAL']
    negative_df = filtered_df[filtered_df['sentiment_label'] == 'NEGATIVE']
    sorted_comments = pd.concat([positive_df,neutral_df,negative_df]).reset_index(drop=True)

    # st.markdown("##### Select a comment to analyze:")
    # selected_index = st.selectbox(
    #     "Select a comment to analyze:",
    #     options=sorted_comments.index,
    #     format_func=lambda x: f"{sorted_comments.iloc[x]['topic']} - {sorted_comments.iloc[x]['Comment'][:60]}...",
    #     label_visibility="collapsed"
    # )

    # if selected_index is not None:
    #     selected_comment = sorted_comments.iloc[selected_index]
    #     st.markdown("### Selected Comment Details")
    #     with st.container(border=True):
    #         st.markdown(f"**Topic:** `{selected_comment['topic']}`")
    #         st.markdown(f"**Sentiment:** `{selected_comment['sentiment_label']}`")
    #         st.markdown("**Full Comment:**")
    #         st.info(selected_comment['Comment'])
    #         st.markdown("**Automated Summary:**")
    #         st.success(selected_comment['Summary'])

    # st.markdown("---")
    # --- KPI Styling ---
# --- KPI Styling with Dynamic Colors ---
st.markdown("""
    <style>
        .kpi-card {
            padding: 20px;
            border-radius: 12px;
            color: white;
            text-align: center;
            font-family: Arial, sans-serif;
            margin: 10px;
        }
        .card-green { background: linear-gradient(135deg, #23CD6B, #272D2D); }
        .card-red { background: linear-gradient(135deg, #e74c3c, #c0392b); }
        .card-blue { background: linear-gradient(135deg, #3498db, #2980b9); }
        .card-black { background: linear-gradient(135deg, #2c3e50, #34495e); }
        .kpi-title { font-size: 16px; opacity: 0.9; }
        .kpi-value { font-size: 32px; font-weight: bold; margin-top: 10px; }
    </style>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="kpi-card card-black ">
            <div class="kpi-title"> Total Comments</div>
            <div class="kpi-value black">{len(filtered_df)}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="kpi-card card-green">
            <div class="kpi-title"> Positive Feedback</div>
            <div class="kpi-value green">{(positive_df.shape[0]/len(filtered_df))*100:.1f}%</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="kpi-card card-blue">
            <div class="kpi-title"> Neutral Feedback</div>
            <div class="kpi-value blue">{(neutral_df.shape[0]/len(filtered_df))*100:.1f}%</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="kpi-card card-red">
            <div class="kpi-title"> Negative Feedback</div>
            <div class="kpi-value red">{(negative_df.shape[0]/len(filtered_df))*100:.1f}%</div>
        </div>
    """, unsafe_allow_html=True)



st.markdown("")


# Filter for only negative comments
negative_comments_df = filtered_df[filtered_df['sentiment_label'] == 'NEGATIVE'].copy()

if not negative_comments_df.empty:
    # Group by topic and count the number of negative comments
    policy_counts = negative_comments_df['topic'].value_counts().reset_index()
    policy_counts.columns = ['topic', 'negative_comment_count']

    # Create two main columns for the side-by-side layout
    col1, col2 = st.columns([1, 1]) 

    # --- Bar Chart (in the left column) ---
    with col1:
        st.markdown("#### Policies with Most Negative Feedback")
        fig_bar = px.bar(
            policy_counts,
            x='topic',
            y='negative_comment_count',
            color='topic',
            color_discrete_sequence=['#e74c3c'],
            template='plotly_dark',
            labels={'topic': 'Policy/Topic', 'negative_comment_count': 'Number of Negative Comments'},
        )
        fig_bar.update_xaxes(title_text="", tickangle=45)
        fig_bar.update_yaxes(title_text="")
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- Active Policies Scorecard (in the right column) ---
    with col2:
        st.markdown("#### Negative Comments on Active Policies")
        
        # Create a new, nested two-column layout inside the second main column
        nested_cols = st.columns(2)
        
        for i, (topic, count) in enumerate(policy_counts.values):
            # Use the modulo operator to place items in the nested columns
            with nested_cols[i % 2]:
                with st.container(border=True):
                    st.markdown(f"<p style='font-size: 16px;font-weight: bold;'>{topic}</p>", unsafe_allow_html=True)
                    st.markdown(f"<h3 style='color: #e74c3c;'>{count}</h3>", unsafe_allow_html=True)
                    st.markdown("<p>Negative Comments</p>", unsafe_allow_html=True)
else:
    st.info("No negative comments to analyze for policy impact.")

# --- PIE CHART (No changes needed here) ---
# --- PIE + LINE CHART SIDE BY SIDE WITH SPACER ---
col1, spacer, col2 = st.columns([1, 0.2, 1.5])  # spacer in the middle

with col1:
    st.markdown("#### Sentiment Distribution")
    if not filtered_df.empty:
        sentiment_counts = filtered_df['sentiment_label'].value_counts()
        fig_pie = px.pie(
            values=sentiment_counts.values,
            names=sentiment_counts.index,
            color=sentiment_counts.index,
            color_discrete_map=sentiment_colors,
            hole=0.5,
            template='plotly_dark'
        )
        fig_pie.update_layout(showlegend=False)
        st.markdown("""
        <div class="chart-card">
        """, unsafe_allow_html=True)
        st.plotly_chart(fig_pie, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No data to display in pie chart for the selected range.")

with col2:
    st.markdown("#### Sentiment Over Time")
    time_agg = st.radio(
        "View trend by:",
        ("Daily", "Weekly", "Monthly", "Yearly"),
        horizontal=True,
    )

    df_trend = filtered_df.copy()

    if not df_trend.empty:
        if time_agg == 'Yearly':
            df_trend['time_period'] = df_trend['timestamp'].dt.to_period('Y').astype(str)
        elif time_agg == 'Monthly':
            df_trend['time_period'] = df_trend['timestamp'].dt.to_period('M').astype(str)
        elif time_agg == 'Weekly':
            df_trend['time_period'] = df_trend['timestamp'].dt.to_period('W').apply(lambda r: r.start_time).dt.date.astype(str)
        else:  # Daily
            df_trend['time_period'] = df_trend['timestamp'].dt.date.astype(str)

        sentiment_over_time = df_trend.groupby(['time_period', 'sentiment_label']).size().reset_index(name='count')

        fig_trend = px.line(
            sentiment_over_time,
            x='time_period',
            y='count',
            color='sentiment_label',
            markers=True,
            color_discrete_map=sentiment_colors,
            template='plotly_dark',
            labels={"time_period": f"Trend ({time_agg})"}
        )
        fig_trend.update_xaxes(categoryorder='category ascending')
        st.markdown("""
        <div class="chart-box">
        """, unsafe_allow_html=True)
        st.plotly_chart(fig_trend, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No data to display in trend chart for the selected range.")

st.markdown("---")

# --- Display the full, colored dataframe (NOW USES sorted_comments from filtered data) ---
st.markdown("##### All Comments in Selected Date Range")
def highlight_sentiment(row):
    color = sentiment_colors.get(row['sentiment_label'], '#FFFFFF')
    return [f'background-color: {color}20'] * len(row)

st.dataframe(
    sorted_comments[['timestamp', 'topic', 'sentiment_label', 'Comment']].style.apply(highlight_sentiment, axis=1),
    use_container_width=True,
    hide_index=True
)

st.markdown("---")

# --- Aggregate Word Clouds Section (NOW USES filtered_df) ---
# --- Aggregate Word Clouds Section ---
st.subheader("Common Themes in Feedback")

# Create three columns to hold the word clouds
pos_col, neu_col, neg_col  = st.columns(3)

# Positive Word Cloud
with pos_col:
    st.markdown("##### Positive Themes")
    text = " ".join(filtered_df[filtered_df['sentiment_label'] == 'POSITIVE']['Comment'])
    wc_image = create_wordcloud(text, colormap='Greens')
    if wc_image is not None:
        st.image(wc_image, use_container_width=True)
    else:
        st.info("No positive comments to generate a word cloud in this date range.")

# Neutral Word Cloud
with neu_col:
    st.markdown("##### Neutral Themes")
    text = " ".join(filtered_df[filtered_df['sentiment_label'] == 'NEUTRAL']['Comment'])
    wc_image = create_wordcloud(text, colormap='Blues')
    if wc_image is not None:
        st.image(wc_image, use_container_width=True)
    else:
        st.info("No neutral comments to generate a word cloud in this date range.")


# Negative Word Cloud
with neg_col:
    st.markdown("##### Negative Themes")
    text = " ".join(filtered_df[filtered_df['sentiment_label'] == 'NEGATIVE']['Comment'])
    wc_image = create_wordcloud(text, colormap='Reds')
    if wc_image is not None:
        st.image(wc_image, use_container_width=True)
    else:
        st.info("No negative comments to generate a word cloud in this date range.")


st.markdown("")

# --- Dynamic Overall Analysis Section (already uses filtered_df) ---
# --- Dynamic Overall Analysis Section ---
st.subheader("High-Impact Comments to be Tackled at the Earliest")

high_impact_df = filtered_df[filtered_df['sentiment_label'] == 'NEGATIVE'].copy()

if not high_impact_df.empty:
    
    num_columns = 4
    rows = [high_impact_df.iloc[i:i + num_columns] for i in range(0, len(high_impact_df), num_columns)]

    for row_df in rows:
        cols = st.columns(len(row_df))  # Dynamically adjust for last row
        for col, (_, comment) in zip(cols, row_df.iterrows()):
            with col:
                render_high_impact_card(comment)

else:
    st.info("No high-impact comments were found in the selected date range.")
