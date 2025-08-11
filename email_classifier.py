import streamlit as st
import pandas as pd
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report
import imaplib
import email
from email.header import decode_header
import datetime
import time

# Set up NLTK
try:
    nltk.data.find('corpora/stopwords')
    # If we get here, the stopwords resource is available
except LookupError:
    # Download the resources if not available
    nltk.download('stopwords')
    nltk.download('wordnet')

# Initialize lemmatizer
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

# Function to clean and preprocess email text
def preprocess_text(text):
    # Convert to lowercase
    text = text.lower()
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text)
    # Remove special characters and numbers
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Simple tokenization by splitting on whitespace
    tokens = text.split()
    # Remove stopwords and lemmatize
    cleaned_tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words and len(word) > 2]
    return ' '.join(cleaned_tokens)

# Function to extract text from email
def extract_email_content(msg):
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition"))
            
            if "attachment" not in content_disposition:
                if content_type == "text/plain":
                    body += part.get_payload(decode=True).decode("utf-8", errors="ignore")
                elif content_type == "text/html":
                    body += part.get_payload(decode=True).decode("utf-8", errors="ignore")
    else:
        body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
    
    return body

# Function to fetch emails from inbox
def fetch_emails(email_address, password, mail_server='imap.gmail.com', limit=10):
    # Connect to the mail server
    mail = imaplib.IMAP4_SSL(mail_server)
    
    try:
        # Login to the account
        mail.login(email_address, password)
        
        # Select the inbox
        mail.select('INBOX')
        
        # Search for all emails in the inbox
        status, messages = mail.search(None, 'ALL')
        
        email_data = []
        # Convert messages to list of email IDs
        email_ids = messages[0].split()
        
        # Get the latest emails up to the limit
        if len(email_ids) > limit:
            email_ids = email_ids[-limit:]
        
        for e_id in email_ids:
            # Fetch the email
            status, msg_data = mail.fetch(e_id, '(RFC822)')
            
            for response in msg_data:
                if isinstance(response, tuple):
                    msg = email.message_from_bytes(response[1])
                    
                    # Get subject
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")
                    
                    # Get sender
                    from_, encoding = decode_header(msg.get("From", ""))[0]
                    if isinstance(from_, bytes):
                        from_ = from_.decode(encoding if encoding else "utf-8", errors="ignore")
                    
                    # Get date
                    date_str = msg["Date"]
                    
                    # Get body
                    body = extract_email_content(msg)
                    
                    # Add to email data
                    email_data.append({
                        "subject": subject,
                        "from": from_,
                        "date": date_str,
                        "body": body
                    })
        
        # Close the connection
        mail.close()
        mail.logout()
        
        return email_data
    
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return []

# Load or create sample training data
@st.cache_data
def load_training_data():
    # In a real application, you would use actual labeled emails
    # This is just a simplified example
    data = {
        'text': [
            "URGENT: Your account will be suspended today if you don't update your information",
            "Dear Sir, I am a Nigerian prince with millions of dollars to share with you",
            "Meeting scheduled for tomorrow at 10 AM, please prepare your presentation",
            "IMPORTANT: Project deadline extended to next Friday",
            "Exclusive offer: 90% off all products for the next 24 hours only!",
            "Your Amazon package has been shipped and will arrive tomorrow",
            "ACTION REQUIRED: Please complete your health insurance form by end of day",
            "Congratulations! You've won an iPhone 15 Pro Max, click here to claim",
            "Reminder: Quarterly review meeting today at 3 PM in conference room B",
            "URGENT: Security alert detected on your account, immediate action required",
            "Free trial ending soon: Upgrade your subscription to maintain access",
            "New company policy regarding remote work effective from next month",
            "Hot singles in your area want to meet you tonight!",
            "Your credit card statement is now available for viewing",
            "ALERT: Suspicious login attempt detected on your account",
        ],
        'category': [
            'urgent', 'spam', 'general', 'urgent', 'spam',
            'general', 'urgent', 'spam', 'general', 'urgent',
            'general', 'general', 'spam', 'general', 'urgent'
        ]
    }
    return pd.DataFrame(data)

# Train the email categorization model
@st.cache_resource
def train_model():
    # Get training data
    df = load_training_data()
    
    # Preprocess the text
    df['processed_text'] = df['text'].apply(preprocess_text)
    
    # Create features and labels
    X = df['processed_text']
    y = df['category']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Create TF-IDF features
    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    # Train a Naive Bayes classifier
    clf = MultinomialNB()
    clf.fit(X_train_tfidf, y_train)
    
    # Evaluate model
    y_pred = clf.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    
    return vectorizer, clf, accuracy

# Function to categorize emails
def categorize_email(email_content, vectorizer, classifier):
    # Preprocess the email content
    processed_content = preprocess_text(email_content)
    
    # Transform text to TF-IDF features
    features = vectorizer.transform([processed_content])
    
    # Predict category
    category = classifier.predict(features)[0]
    
    # Get probability scores
    probabilities = classifier.predict_proba(features)[0]
    category_indices = {cat: i for i, cat in enumerate(classifier.classes_)}
    confidence = probabilities[category_indices[category]]
    
    return category, confidence

# Streamlit UI
st.title("Email Categorization System")

# Sidebar with options
st.sidebar.title("Options")
option = st.sidebar.selectbox(
    "Choose an option",
    ["Demo with Sample Emails", "Connect to Email Account"]
)

if option == "Demo with Sample Emails":
    # Load the model
    with st.spinner("Loading the AI model..."):
        vectorizer, classifier, accuracy = train_model()
    
    st.success(f"Model loaded successfully with accuracy: {accuracy:.2%}")
    
    # Load sample emails
    sample_emails = load_training_data()
    
    # Display sample emails with categorization
    st.subheader("Sample Email Categorization")
    
    # Create a container for emails
    email_container = st.container()
    
    with email_container:
        for i, row in sample_emails.sample(5).iterrows():
            col1, col2 = st.columns([4, 1])
              # Categorize the email
            category, confidence = categorize_email(row['text'], vectorizer, classifier)
            # Display email content and category with appropriate color
            with col1:
                st.text_area(f"Email #{i}", row['text'], height=100, key=f"email_{i}")
            
            with col2:
                if category == "urgent":
                    st.success(f"**{category.upper()}**\n{confidence:.2%} confidence")  # Changed to green (success)
                elif category == "spam":
                    st.error(f"**{category.upper()}**\n{confidence:.2%} confidence")    # Changed to red (error)
                else:
                    st.warning(f"**{category.upper()}**\n{confidence:.2%} confidence")  # Changed to yellow (warning)    
    # Test your own email
    st.subheader("Test with Your Own Text")
    user_input = st.text_area("Enter email text to categorize", "", height=150)
    
    # Center the Categorize button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        categorize_clicked = st.button("Categorize", type="primary")
    
    if categorize_clicked:
        if user_input:
            category, confidence = categorize_email(user_input, vectorizer, classifier)
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write("**Your Email:**")
                st.write(user_input)
            
            with col2:
                if category == "urgent":
                    st.success(f"**{category.upper()}**\n{confidence:.2%} confidence")  # Changed to green (success)
                elif category == "spam":
                    st.error(f"**{category.upper()}**\n{confidence:.2%} confidence")    # Changed to red (error)
                else:
                    st.warning(f"**{category.upper()}**\n{confidence:.2%} confidence")  # Changed to yellow (warning)
        else:
            st.error("Please enter some text to categorize.")

elif option == "Connect to Email Account":
    st.subheader("Connect to Your Email Account")
    
    # Email account details
    email_address = st.text_input("Email Address")
    password = st.text_input("Password", type="password")
    mail_server = st.text_input("Mail Server", value="imap.gmail.com")
    email_limit = st.slider("Number of emails to fetch", 5, 50, 10)
    
    # Center the Connect and Categorize button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        connect_clicked = st.button("Connect and Categorize", type="primary")
    
    if connect_clicked:
        if email_address and password:
            # Load the model
            with st.spinner("Loading the AI model..."):
                vectorizer, classifier, accuracy = train_model()
            
            # Fetch emails
            with st.spinner("Fetching emails from your inbox..."):
                emails = fetch_emails(email_address, password, mail_server, email_limit)
            
            if emails:
                st.success(f"Successfully fetched {len(emails)} emails.")
                
                # Create tabs for different categories
                urgent_tab, general_tab, spam_tab = st.tabs(["Urgent", "General", "Spam"])
                
                # Process and categorize each email
                urgent_emails = []
                general_emails = []
                spam_emails = []
                
                for i, email_data in enumerate(emails):
                    # Extract necessary information
                    subject = email_data.get("subject", "No Subject")
                    sender = email_data.get("from", "Unknown Sender")
                    date = email_data.get("date", "Unknown Date")
                    body = email_data.get("body", "")
                    
                    # Combine subject and body for categorization
                    content = f"{subject} {body}"
                    
                    # Categorize the email
                    category, confidence = categorize_email(content, vectorizer, classifier)
                    
                    # Add email to respective list
                    email_info = {
                        "id": i,
                        "subject": subject,
                        "sender": sender,
                        "date": date,
                        "body": body[:200] + "..." if len(body) > 200 else body,
                        "confidence": confidence
                    }
                    
                    if category == "urgent":
                        urgent_emails.append(email_info)
                    elif category == "general":
                        general_emails.append(email_info)
                    else:
                        spam_emails.append(email_info)
                
                # Display emails in each tab
                with urgent_tab:
                    if urgent_emails:
                        st.write(f"**{len(urgent_emails)} Urgent Emails**")
                        for email_info in urgent_emails:
                            with st.expander(f"From: {email_info['sender']} - Subject: {email_info['subject']}"):
                                st.write(f"**Date:** {email_info['date']}")
                                st.write(f"**Confidence:** {email_info['confidence']:.2%}")
                                st.text_area(f"Body", email_info['body'], height=100, key=f"urgent_{email_info['id']}")
                    else:
                        st.write("No urgent emails found.")
                
                with general_tab:
                    if general_emails:
                        st.write(f"**{len(general_emails)} General Emails**")
                        for email_info in general_emails:
                            with st.expander(f"From: {email_info['sender']} - Subject: {email_info['subject']}"):
                                st.write(f"**Date:** {email_info['date']}")
                                st.write(f"**Confidence:** {email_info['confidence']:.2%}")
                                st.text_area(f"Body", email_info['body'], height=100, key=f"general_{email_info['id']}")
                    else:
                        st.write("No general emails found.")
                
                with spam_tab:
                    if spam_emails:
                        st.write(f"**{len(spam_emails)} Spam Emails**")
                        for email_info in spam_emails:
                            with st.expander(f"From: {email_info['sender']} - Subject: {email_info['subject']}"):
                                st.write(f"**Date:** {email_info['date']}")
                                st.write(f"**Confidence:** {email_info['confidence']:.2%}")
                                st.text_area(f"Body", email_info['body'], height=100, key=f"spam_{email_info['id']}")
                    else:
                        st.write("No spam emails found.")
                        
            else:
                st.error("Failed to fetch emails. Please check your credentials and try again.")
        else:
            st.error("Email address and password are required.")


