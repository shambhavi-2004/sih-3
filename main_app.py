import streamlit as st
import pandas as pd
import os
import csv
from datetime import datetime
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# --- Global Configurations ---
st.set_page_config(
    page_title="MCA Portal Clone",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Session State for Page Navigation ---
if 'view' not in st.session_state:
    st.session_state.view = 'home'
if 'selected_service' not in st.session_state:
    st.session_state.selected_service = None

# --- File Path and Data Management ---
file_path = "data/comments.csv"
if not os.path.exists("data"):
    os.makedirs("data")

if not os.path.exists(file_path):
    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "topic", "comment_text"])

# --- AI Data Loading (Robust) ---
@st.cache_data(show_spinner="Analyzing comments...")
def load_and_analyze_data():
    if os.path.getsize(file_path) == 0:
        return pd.DataFrame()

    df = pd.read_csv(file_path)

    required_cols = ['timestamp', 'topic', 'comment_text']
    if not all(col in df.columns for col in required_cols):
        return pd.DataFrame()

    df['sentiment_label'] = df['comment_text'].apply(lambda x: get_sentiment(x)[0])
    df['sentiment_score'] = df['comment_text'].apply(lambda x: get_sentiment(x)[1])
    df['summary'] = df['comment_text'].apply(get_summary)

    return df

# --- Custom CSS for the UI ---
st.markdown("""
<style>
/* Main body container styling to match the portal's background */
.st-emotion-cache-183l9l1 { /* Streamlit's main content container */
    background-color: #f7f7f7;
    padding: 20px;
}

/* Custom Navigation Bar Styling */
.navbar {
    background-color: #004085; /* MCA Portal's official blue */
    padding: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: white;
    font-family: Arial, sans-serif;
    box-shadow: 0 2px 4px 0 rgba(0,0,0,0.1);
}

.navbar .logo {
    font-size: 24px;
    font-weight: bold;
    margin-right: 20px;
}

.navbar .nav-links {
    display: flex;
}

.navbar .nav-links a {
    color: white;
    text-decoration: none;
    padding: 10px 15px;
    font-size: 16px;
    font-weight: bold;
}

.navbar .nav-links a:hover {
    background-color: #005A9C;
    border-radius: 5px;
}

/* Card styling */
.st-emotion-cache-5rimss {
    background-color: white;
    box-shadow: 0 4px 8px 0 rgba(0,0,0,0.1);
    transition: 0.3s;
    border-radius: 5px;
    padding: 20px;
    border: none !important;
}

.st-emotion-cache-5rimss:hover {
    box-shadow: 0 8px 16px 0 rgba(0,0,0,0.2);
}

/* "MORE" button styling */
.st-emotion-cache-1x4x11z {
    background-color: #004085;
    color: white;
    border: none;
    padding: 10px 20px;
    text-align: center;
    text-decoration: none;
    display: inline-block;
    font-size: 16px;
    margin: 4px 2px;
    cursor: pointer;
    border-radius: 4px;
}

/* Hide default Streamlit header and footer */
.st-emotion-cache-j7qwjs { /* Top Streamlit header */
    display: none;
}
.st-emotion-cache-1c1919o { /* Top Streamlit menu bar */
    display: none;
}
</style>
""", unsafe_allow_html=True)

# --- UI Components and Logic ---
def render_navbar():
    st.markdown(f"""
    <div class="navbar">
        <div class="logo">MCA</div>
        <div class="nav-links">
            <a href="#">Home</a>
            <a href="#">Dashboard</a>
            <a href="#">Contact Us</a>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_service_card(title, description, image_url, button_key):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.image(image_url, use_container_width=True)
        st.markdown(f"<p>{description}</p>", unsafe_allow_html=True)
        
        if st.button("MORE →", key=button_key, use_container_width=True):
            st.session_state.view = 'details'
            st.session_state.selected_service = title
            st.rerun()

def render_comment_form(service_title):
    st.header(service_title)
    st.markdown("---")
    
    st.subheader("Give your comments or suggest a link")
    st.markdown("Fields marked with asterisk (*) are mandatory.")
    
    with st.form("comment_form"):
        st.radio("Is this link relevant *", options=["Yes", "Some What", "No"])
        comment_text = st.text_area("Give your comments or suggest a link *")
        
        st.image("https://www.mca.gov.in/captcha?imageid=1234", width=150)
        st.text_input("Enter the characters (case sensitive) shown in the image. *")
        
        submitted = st.form_submit_button("Submit")
        
        if submitted:
            if comment_text:
                with open(file_path, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), service_title, comment_text])
                st.success("Thank you for your feedback! Your comment has been submitted.")
            else:
                st.error("Please enter a comment before submitting.")

def render_dashboard():
    st.title("Public Feedback Dashboard")
    st.markdown("---")
    
    df_comments = load_and_analyze_data()
    
    if not df_comments.empty:
        sentiment_counts = df_comments['sentiment_label'].value_counts()
        
        st.metric(label="Total Comments", value=len(df_comments))
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Overall Sentiment Distribution")
            fig, ax = plt.subplots()
            ax.pie(sentiment_counts, labels=sentiment_counts.index, autopct='%1.1f%%', startangle=90, colors=['#66b3ff','#99ff99','#ff9999'])
            ax.axis('equal')
            st.pyplot(fig)
            
        with col2:
            st.subheader("Sentiment by Topic")
            topic_sentiment = df_comments.groupby('topic')['sentiment_label'].value_counts(normalize=True).unstack(fill_value=0)
            st.bar_chart(topic_sentiment)

        st.subheader("Word Cloud for Negative Comments")
        negative_comments = " ".join(df_comments[df_comments['sentiment_label'] == 'NEGATIVE']['comment_text'].astype(str))
        if negative_comments:
            wordcloud = WordCloud(width=800, height=400, background_color='white').generate(negative_comments)
            fig, ax = plt.subplots()
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            st.pyplot(fig)
        else:
            st.info("No negative comments to display.")
    else:
        st.info("No comments have been submitted yet.")

# --- Main App Logic ---
render_navbar()

st.sidebar.title("Navigation")
if st.sidebar.button("Home"):
    st.session_state.view = 'home'
    st.session_state.selected_service = None
    st.rerun()
if st.sidebar.button("Dashboard"):
    st.session_state.view = 'dashboard'
    st.session_state.selected_service = None
    st.rerun()

if st.session_state.view == 'home':
    st.header("Ministry of Corporate Affairs")
    st.write("22 services")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        render_service_card(
            title="Check Annual E-filing Status",
            description="Fully online service to check the filing status of companies.",
            image_url="assets/image.png",
            button_key="more_1"
        )
    with col2:
        render_service_card(
            title="Login to Ministry of Corporate Affairs website for E-Filing",
            description="Provides access to all e-filing services and portals.",
            image_url="assets/image2.png",
            button_key="more_2"
        )
    with col3:
        render_service_card(
            title="Online Fee and Payment Services by Ministry of Corporate Affairs",
            description="Secure online portal for paying all government fees and charges.",
            image_url="assets/image3.png",
            button_key="more_3"
        )
        
elif st.session_state.view == 'details':
    if st.session_state.selected_service:
        render_comment_form(st.session_state.selected_service)
    else:
        st.error("Service not found. Please go back to the Home page.")
    
elif st.session_state.view == 'dashboard':
    render_dashboard()