"""
Simple Social Media Response Demo
Demonstrates automated response capabilities without requiring API keys
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
import re

class SimpleSocialMediaResponder:
    def __init__(self):
        """Initialize with basic response templates"""
        self.db_path = Path("simple_social_media.db")
        self.response_templates = {
            'greeting': [
                "Hello! Thanks for reaching out to us!",
                "Hi there! How can we help you today?",
                "Thank you for contacting us!"
            ],
            'complaint': [
                "We're sorry to hear about your experience. We'll look into this right away.",
                "Thank you for bringing this to our attention. We'll resolve this quickly.",
                "We apologize for any inconvenience. Let us make this right."
            ],
            'praise': [
                "Thank you so much for your kind words!",
                "We're thrilled to hear you're happy with our service!",
                "Your feedback means the world to us!"
            ],
            'question': [
                "Great question! Let me help you with that.",
                "Thanks for asking! Here's what I can tell you:",
                "I'd be happy to help answer that for you."
            ],
            'general': [
                "Thanks for your message! We'll get back to you soon.",
                "We appreciate you reaching out to us!",
                "Thank you for contacting us!"
            ]
        }
        
        self.sentiment_keywords = {
            'positive': ['good', 'great', 'excellent', 'amazing', 'love', 'perfect', 'awesome', 'fantastic'],
            'negative': ['bad', 'terrible', 'awful', 'hate', 'worst', 'horrible', 'disappointed', 'frustrated'],
            'question': ['how', 'what', 'when', 'where', 'why', 'can you', 'could you', '?']
        }
        
        self.init_database()
    
    def init_database(self):
        """Initialize simple database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT,
                user_id TEXT,
                message TEXT,
                sentiment TEXT,
                response TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def analyze_sentiment(self, text: str) -> str:
        """Simple keyword-based sentiment analysis"""
        text_lower = text.lower()
        
        positive_count = sum(1 for word in self.sentiment_keywords['positive'] if word in text_lower)
        negative_count = sum(1 for word in self.sentiment_keywords['negative'] if word in text_lower)
        question_count = sum(1 for word in self.sentiment_keywords['question'] if word in text_lower)
        
        if question_count > 0:
            return 'question'
        elif positive_count > negative_count:
            return 'praise'
        elif negative_count > positive_count:
            return 'complaint'
        else:
            return 'general'
    
    def generate_response(self, message: str, platform: str = "general") -> str:
        """Generate appropriate response based on message sentiment"""
        sentiment = self.analyze_sentiment(message)
        
        # Select appropriate template
        if sentiment in self.response_templates:
            import random
            response = random.choice(self.response_templates[sentiment])
        else:
            response = random.choice(self.response_templates['general'])
        
        return response
    
    def process_message(self, platform: str, user_id: str, message: str) -> Dict:
        """Process a message and generate response"""
        sentiment = self.analyze_sentiment(message)
        response = self.generate_response(message, platform)
        
        # Store in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages (platform, user_id, message, sentiment, response)
            VALUES (?, ?, ?, ?, ?)
        """, (platform, user_id, message, sentiment, response))
        
        conn.commit()
        message_id = cursor.lastrowid
        conn.close()
        
        return {
            'id': message_id,
            'platform': platform,
            'user_id': user_id,
            'message': message,
            'sentiment': sentiment,
            'response': response,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_recent_interactions(self, limit: int = 10) -> List[Dict]:
        """Get recent interactions from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM messages 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        columns = ['id', 'platform', 'user_id', 'message', 'sentiment', 'response', 'timestamp']
        return [dict(zip(columns, row)) for row in rows]

def demo():
    """Run a demonstration of the response system"""
    print("=== Simple Social Media Response Demo ===\n")
    
    responder = SimpleSocialMediaResponder()
    
    # Sample messages to process
    sample_messages = [
        ("Twitter", "user123", "Hello! I love your product, it's amazing!"),
        ("Facebook", "user456", "Your service is terrible. I'm very disappointed."),
        ("Instagram", "user789", "How can I return an item?"),
        ("LinkedIn", "user101", "What are your business hours?"),
        ("Twitter", "user202", "Thanks for the quick delivery!"),
        ("Facebook", "user303", "This is the worst experience ever!"),
        ("Instagram", "user404", "When will my order arrive?"),
        ("General", "user505", "Hi there, just wanted to say hello")
    ]
    
    print("Processing sample messages...")
    print("=" * 80)
    
    for platform, user_id, message in sample_messages:
        result = responder.process_message(platform, user_id, message)
        
        print(f"Platform: {result['platform']}")
        print(f"User: {result['user_id']}")
        print(f"Message: {result['message']}")
        print(f"Sentiment: {result['sentiment']}")
        print(f"Response: {result['response']}")
        print("-" * 40)
    
    print(f"\n✅ Processed {len(sample_messages)} messages successfully!")
    
    # Show recent interactions
    print("\nRecent Interactions:")
    print("=" * 80)
    
    recent = responder.get_recent_interactions(5)
    for interaction in recent:
        print(f"[{interaction['timestamp']}] {interaction['platform']} - {interaction['sentiment']}")
        print(f"Message: {interaction['message']}")
        print(f"Response: {interaction['response']}")
        print("-" * 40)
    
    print("\n🎉 Demo completed! The response automation system is working.")
    print("\nFeatures demonstrated:")
    print("• Sentiment analysis (positive, negative, question detection)")
    print("• Automated response generation")
    print("• Multi-platform support")
    print("• Database storage and retrieval")
    print("• Real-time message processing")

if __name__ == "__main__":
    demo()
