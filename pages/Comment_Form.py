# pages/1_✍️_Comment_Form.py
import streamlit as st
import os
import csv
from datetime import datetime

# Set the page configuration
st.set_page_config(page_title="Submit a Comment", page_icon="✍️")

# --- App Content ---
st.title("Public Consultation Portal")
st.subheader("Share Your Opinion")

# Define the file path for the database
file_path = "data/comments.csv"

# Ensure the 'data' directory exists
if not os.path.exists("data"):
    os.makedirs("data")
    
# Check if the CSV file exists. If not, create it with the header row.
if not os.path.exists(file_path):
    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "topic", "comment_text"])

# --- Comment Submission Form ---
with st.form("comment_form"):
    st.write("Please provide your feedback on the proposed policy.")
    
    # Dropdown for selecting a topic
    topic = st.selectbox(
        "Select a Topic",
        ("Proposed Tax Policy", "Environmental Regulations", "Public Infrastructure Project")
    )
    
    # Text area for the user to write their comment
    comment_text = st.text_area("Your Comment")
    
    # Form submission button
    submitted = st.form_submit_button("Submit Comment")
    
    # Process the form submission
    if submitted:
        if comment_text:
            # Append the new comment to the CSV file
            with open(file_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # The writerow function automatically handles quoting for commas
                writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), topic, comment_text])
            st.success("Thank you for your feedback! Your comment has been submitted.")
        else:
            st.error("Please enter a comment before submitting.")

# Provide an informative message at the bottom
st.info("Your feedback is valuable and helps us in the policy-making process.")