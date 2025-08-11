"""
Social Media Response Automation
AI-powered automated responses to comments, messages, and mentions
"""

import openai
import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import sqlite3
from pathlib import Path
import json
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SocialMediaResponder:
    def __init__(self, openai_api_key: str = None, platform_configs: Dict = None):
        """Initialize the social media responder with AI capabilities"""
        self.openai_client = None
        if openai_api_key:
            openai.api_key = openai_api_key
            self.openai_client = openai
        
        self.platform_configs = platform_configs or {}
        self.db_path = Path(__file__).parent / "social_media.db"
        
        # Response templates and rules
        self.response_rules = self._load_response_rules()
        self.sentiment_thresholds = {
            'positive': 0.1,
            'neutral': -0.1,
            'negative': -0.1
        }
        
        self.init_database()
    
    def init_database(self):
        """Initialize database tables for responses and interactions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Comments/mentions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                interaction_type TEXT NOT NULL, -- comment, mention, dm
                original_post_id TEXT,
                interaction_id TEXT UNIQUE NOT NULL,
                author_username TEXT,
                author_display_name TEXT,
                content TEXT NOT NULL,
                sentiment_score REAL,
                sentiment_label TEXT,
                priority_score INTEGER DEFAULT 1,
                status TEXT DEFAULT 'pending', -- pending, responded, ignored
                responded_at DATETIME,
                response_content TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                needs_human_review BOOLEAN DEFAULT FALSE
            )
        """)
        
        # Response templates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS response_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                template TEXT NOT NULL,
                priority INTEGER DEFAULT 1,
                usage_count INTEGER DEFAULT 0,
                effectiveness_score REAL DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Auto-response rules table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS response_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT NOT NULL,
                platform TEXT,
                trigger_keywords TEXT, -- JSON array
                response_action TEXT, -- auto_reply, escalate, ignore
                response_template_id INTEGER,
                is_active BOOLEAN DEFAULT TRUE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        
        # Initialize default templates and rules
        self._initialize_default_templates()
    
    def _load_response_rules(self) -> Dict:
        """Load response rules and guidelines"""
        return {
            'auto_respond_to': [
                'thank you', 'thanks', 'great post', 'love this', 'awesome',
                'question', 'how', 'what', 'when', 'where', 'why',
                'help', 'support', 'issue', 'problem'
            ],
            'escalate_keywords': [
                'angry', 'furious', 'terrible', 'worst', 'hate', 'lawsuit',
                'legal', 'complaint', 'refund', 'cancel', 'unsubscribe'
            ],
            'positive_keywords': [
                'great', 'awesome', 'love', 'amazing', 'excellent', 'fantastic',
                'wonderful', 'perfect', 'brilliant', 'outstanding'
            ],
            'negative_keywords': [
                'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst',
                'disappointing', 'frustrated', 'angry', 'annoyed'
            ]
        }
    
    def _initialize_default_templates(self):
        """Initialize default response templates"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        default_templates = [
            # Positive responses
            ("gratitude", "positive", "Thank you so much! 😊 We're thrilled you enjoyed our content!", 1),
            ("compliment", "positive", "We really appreciate your kind words! 🙏 It means a lot to our team.", 1),
            ("engagement", "positive", "Thanks for engaging with our post! We love connecting with our community. ❤️", 1),
            
            # Neutral/Question responses
            ("question", "neutral", "Great question! Let me help you with that. 🤔", 1),
            ("information", "neutral", "Thanks for your interest! Here's some additional information that might help.", 1),
            ("general", "neutral", "Thanks for your comment! We appreciate you being part of our community.", 1),
            
            # Negative responses
            ("concern", "negative", "We understand your concern and take all feedback seriously. Please DM us so we can help resolve this.", 2),
            ("complaint", "negative", "We're sorry to hear about your experience. Our team would like to make this right. Please contact us directly.", 3),
            ("criticism", "negative", "Thank you for your feedback. We're always looking to improve and will consider your suggestions.", 1),
        ]
        
        for category, sentiment, template, priority in default_templates:
            cursor.execute("""
                INSERT OR IGNORE INTO response_templates (category, sentiment, template, priority)
                VALUES (?, ?, ?, ?)
            """, (category, sentiment, template, priority))
        
        conn.commit()
        conn.close()
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of text using AI or fallback method"""
        if self.openai_client:
            return self._ai_sentiment_analysis(text)
        else:
            return self._rule_based_sentiment_analysis(text)
    
    def _ai_sentiment_analysis(self, text: str) -> Dict:
        """Use AI for sentiment analysis"""
        try:
            prompt = f"""
            Analyze the sentiment of this social media comment/message:
            "{text}"
            
            Provide:
            1. Sentiment label (positive, negative, neutral)
            2. Confidence score (0-1)
            3. Key emotion (if any): joy, anger, sadness, fear, surprise, disgust
            4. Priority level (1-5, where 5 is urgent/needs immediate attention)
            5. Recommended action: auto_reply, human_review, escalate, ignore
            
            Format as JSON.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a social media sentiment analysis expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logger.error(f"AI sentiment analysis failed: {e}")
            return self._rule_based_sentiment_analysis(text)
    
    def _rule_based_sentiment_analysis(self, text: str) -> Dict:
        """Fallback rule-based sentiment analysis"""
        text_lower = text.lower()
        
        positive_count = sum(1 for word in self.response_rules['positive_keywords'] if word in text_lower)
        negative_count = sum(1 for word in self.response_rules['negative_keywords'] if word in text_lower)
        escalate_count = sum(1 for word in self.response_rules['escalate_keywords'] if word in text_lower)
        
        if escalate_count > 0:
            sentiment = "negative"
            priority = 5
            action = "escalate"
        elif negative_count > positive_count:
            sentiment = "negative"
            priority = 3
            action = "human_review"
        elif positive_count > 0:
            sentiment = "positive"
            priority = 1
            action = "auto_reply"
        else:
            sentiment = "neutral"
            priority = 2
            action = "auto_reply"
        
        confidence = min(0.8, abs(positive_count - negative_count) * 0.2 + 0.4)
        
        return {
            "sentiment_label": sentiment,
            "confidence": confidence,
            "priority_level": priority,
            "recommended_action": action,
            "key_emotion": "unknown"
        }
    
    def generate_response(self, interaction_content: str, sentiment_data: Dict, 
                         platform: str = "general") -> Dict:
        """Generate appropriate response based on content and sentiment"""
        sentiment = sentiment_data.get('sentiment_label', 'neutral')
        priority = sentiment_data.get('priority_level', 2)
        
        if self.openai_client:
            return self._ai_generate_response(interaction_content, sentiment_data, platform)
        else:
            return self._template_generate_response(interaction_content, sentiment, priority)
    
    def _ai_generate_response(self, content: str, sentiment_data: Dict, platform: str) -> Dict:
        """Generate response using AI"""
        try:
            sentiment = sentiment_data.get('sentiment_label', 'neutral')
            emotion = sentiment_data.get('key_emotion', 'unknown')
            
            prompt = f"""
            Generate a professional, friendly social media response to this {sentiment} comment/message:
            "{content}"
            
            Guidelines:
            1. Platform: {platform}
            2. Tone: Professional but friendly
            3. Length: Keep it concise (under 280 characters for Twitter)
            4. Include appropriate emoji if suitable
            5. Be helpful and engaging
            6. Match the sentiment appropriately
            
            If this is a complaint or negative feedback, offer to help privately.
            If it's positive, show appreciation.
            If it's a question, offer helpful information.
            
            Provide just the response text, nothing else.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a social media manager creating engaging, helpful responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            generated_response = response.choices[0].message.content.strip()
            
            return {
                "response": generated_response,
                "method": "ai_generated",
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"AI response generation failed: {e}")
            return self._template_generate_response(content, sentiment_data.get('sentiment_label'), sentiment_data.get('priority_level', 2))
    
    def _template_generate_response(self, content: str, sentiment: str, priority: int) -> Dict:
        """Generate response using templates"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Find appropriate template
        cursor.execute("""
            SELECT template, category FROM response_templates
            WHERE sentiment = ? AND priority <= ?
            ORDER BY priority DESC, usage_count ASC
            LIMIT 1
        """, (sentiment, priority))
        
        result = cursor.fetchone()
        
        if result:
            template, category = result
            
            # Update usage count
            cursor.execute("""
                UPDATE response_templates 
                SET usage_count = usage_count + 1
                WHERE template = ?
            """, (template,))
            
            conn.commit()
            conn.close()
            
            return {
                "response": template,
                "method": "template",
                "category": category,
                "confidence": 0.6
            }
        else:
            conn.close()
            return {
                "response": "Thank you for your comment! We appreciate your engagement with our content.",
                "method": "fallback",
                "confidence": 0.4
            }
    
    def process_interaction(self, platform: str, interaction_type: str, 
                          interaction_id: str, author_username: str,
                          content: str, original_post_id: str = None) -> Dict:
        """Process a single interaction (comment, mention, DM)"""
        
        # Analyze sentiment
        sentiment_data = self.analyze_sentiment(content)
        
        # Store interaction in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO interactions 
                (platform, interaction_type, interaction_id, author_username, 
                 content, sentiment_score, sentiment_label, priority_score, original_post_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                platform, interaction_type, interaction_id, author_username,
                content, sentiment_data.get('confidence', 0), 
                sentiment_data.get('sentiment_label', 'neutral'),
                sentiment_data.get('priority_level', 2), original_post_id
            ))
            
            interaction_db_id = cursor.lastrowid
            
            # Determine if auto-response is appropriate
            action = sentiment_data.get('recommended_action', 'auto_reply')
            
            if action == 'auto_reply' and sentiment_data.get('priority_level', 2) <= 3:
                # Generate and send response
                response_data = self.generate_response(content, sentiment_data, platform)
                
                if response_data and response_data.get('response'):
                    # Update database with response
                    cursor.execute("""
                        UPDATE interactions 
                        SET status = 'responded', responded_at = ?, response_content = ?
                        WHERE id = ?
                    """, (datetime.now(), response_data['response'], interaction_db_id))
                    
                    result = {
                        "action_taken": "auto_responded",
                        "response": response_data['response'],
                        "sentiment": sentiment_data,
                        "confidence": response_data.get('confidence', 0.5)
                    }
                else:
                    cursor.execute("""
                        UPDATE interactions 
                        SET needs_human_review = TRUE
                        WHERE id = ?
                    """, (interaction_db_id,))
                    
                    result = {
                        "action_taken": "flagged_for_review",
                        "reason": "Could not generate appropriate response",
                        "sentiment": sentiment_data
                    }
            
            elif action == 'escalate' or sentiment_data.get('priority_level', 2) >= 4:
                cursor.execute("""
                    UPDATE interactions 
                    SET needs_human_review = TRUE, status = 'escalated'
                    WHERE id = ?
                """, (interaction_db_id,))
                
                result = {
                    "action_taken": "escalated",
                    "reason": "High priority or negative sentiment detected",
                    "sentiment": sentiment_data
                }
            
            else:
                cursor.execute("""
                    UPDATE interactions 
                    SET needs_human_review = TRUE
                    WHERE id = ?
                """, (interaction_db_id,))
                
                result = {
                    "action_taken": "queued_for_review",
                    "sentiment": sentiment_data
                }
            
            conn.commit()
            return result
            
        except Exception as e:
            logger.error(f"Error processing interaction: {e}")
            return {"action_taken": "error", "error": str(e)}
        finally:
            conn.close()
    
    def batch_process_interactions(self, interactions: List[Dict]) -> List[Dict]:
        """Process multiple interactions in batch"""
        results = []
        
        for interaction in interactions:
            result = self.process_interaction(
                platform=interaction.get('platform'),
                interaction_type=interaction.get('type'),
                interaction_id=interaction.get('id'),
                author_username=interaction.get('author'),
                content=interaction.get('content'),
                original_post_id=interaction.get('post_id')
            )
            results.append(result)
        
        return results
    
    def get_pending_reviews(self) -> List[Dict]:
        """Get interactions that need human review"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, platform, interaction_type, author_username, content, 
                   sentiment_label, priority_score, created_at
            FROM interactions
            WHERE needs_human_review = TRUE AND status != 'responded'
            ORDER BY priority_score DESC, created_at ASC
        """)
        
        pending_reviews = []
        for row in cursor.fetchall():
            pending_reviews.append({
                'id': row[0],
                'platform': row[1],
                'type': row[2],
                'author': row[3],
                'content': row[4],
                'sentiment': row[5],
                'priority': row[6],
                'created_at': row[7]
            })
        
        conn.close()
        return pending_reviews
    
    def mark_reviewed(self, interaction_id: int, human_response: str = None):
        """Mark an interaction as reviewed by human"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE interactions 
            SET needs_human_review = FALSE, status = 'reviewed',
                response_content = COALESCE(?, response_content),
                responded_at = ?
            WHERE id = ?
        """, (human_response, datetime.now(), interaction_id))
        
        conn.commit()
        conn.close()
    
    def get_response_analytics(self, days_back: int = 30) -> Dict:
        """Get analytics on response performance"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        start_date = datetime.now() - timedelta(days=days_back)
        
        # Overall stats
        cursor.execute("""
            SELECT 
                COUNT(*) as total_interactions,
                SUM(CASE WHEN status = 'responded' THEN 1 ELSE 0 END) as auto_responded,
                SUM(CASE WHEN needs_human_review = TRUE THEN 1 ELSE 0 END) as human_reviews,
                AVG(priority_score) as avg_priority
            FROM interactions
            WHERE created_at >= ?
        """, (start_date,))
        
        overall_stats = cursor.fetchone()
        
        # Sentiment breakdown
        cursor.execute("""
            SELECT sentiment_label, COUNT(*) as count
            FROM interactions
            WHERE created_at >= ?
            GROUP BY sentiment_label
        """, (start_date,))
        
        sentiment_breakdown = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Platform breakdown
        cursor.execute("""
            SELECT platform, COUNT(*) as count,
                   SUM(CASE WHEN status = 'responded' THEN 1 ELSE 0 END) as responded
            FROM interactions
            WHERE created_at >= ?
            GROUP BY platform
        """, (start_date,))
        
        platform_breakdown = {}
        for row in cursor.fetchall():
            platform_breakdown[row[0]] = {
                'total': row[1],
                'auto_responded': row[2],
                'response_rate': row[2] / row[1] if row[1] > 0 else 0
            }
        
        conn.close()
        
        return {
            'total_interactions': overall_stats[0] or 0,
            'auto_responded': overall_stats[1] or 0,
            'human_reviews_needed': overall_stats[2] or 0,
            'avg_priority': overall_stats[3] or 0,
            'response_rate': (overall_stats[1] or 0) / (overall_stats[0] or 1),
            'sentiment_breakdown': sentiment_breakdown,
            'platform_breakdown': platform_breakdown
        }


# Example usage and demo
if __name__ == "__main__":
    # Initialize responder (without OpenAI for demo)
    responder = SocialMediaResponder()
    
    # Demo interactions
    demo_interactions = [
        {
            'platform': 'twitter',
            'type': 'comment',
            'id': 'tweet_123',
            'author': 'user1',
            'content': 'Love this post! Really helpful tips.',
            'post_id': 'original_post_1'
        },
        {
            'platform': 'facebook',
            'type': 'comment',
            'id': 'fb_456',
            'author': 'user2',
            'content': 'How do I get started with this?',
            'post_id': 'original_post_2'
        },
        {
            'platform': 'instagram',
            'type': 'comment',
            'id': 'ig_789',
            'author': 'user3',
            'content': 'This is terrible. Worst service ever!',
            'post_id': 'original_post_3'
        }
    ]
    
    print("Processing demo interactions...")
    results = responder.batch_process_interactions(demo_interactions)
    
    for i, result in enumerate(results, 1):
        print(f"\nInteraction {i}:")
        print(f"Action taken: {result.get('action_taken')}")
        if 'response' in result:
            print(f"Generated response: {result['response']}")
        if 'sentiment' in result:
            sentiment = result['sentiment']
            print(f"Sentiment: {sentiment.get('sentiment_label')} (confidence: {sentiment.get('confidence', 0):.2f})")
    
    # Get pending reviews
    print("\n" + "="*50)
    pending = responder.get_pending_reviews()
    print(f"Interactions pending human review: {len(pending)}")
    
    for item in pending:
        print(f"- {item['platform']}: {item['content'][:50]}... (Priority: {item['priority']})")
    
    # Get analytics
    print("\n" + "="*50)
    analytics = responder.get_response_analytics()
    print("Response Analytics:")
    print(f"Total interactions: {analytics['total_interactions']}")
    print(f"Auto-response rate: {analytics['response_rate']:.1%}")
    print(f"Sentiment breakdown: {analytics['sentiment_breakdown']}")
    print(f"Platform breakdown: {analytics['platform_breakdown']}")
