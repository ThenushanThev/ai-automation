
import openai
import requests
import json
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Optional
import sqlite3
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContentCurator:
    def __init__(self, openai_api_key: str = None):
        """Initialize the content curator with AI capabilities"""
        self.openai_client = None
        if openai_api_key:
            openai.api_key = openai_api_key
            self.openai_client = openai
        
        # Initialize database
        self.db_path = Path(__file__).parent / "social_media.db"
        self.init_database()
    
    def init_database(self):
        """Initialize the social media database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Content table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                content_type TEXT NOT NULL,
                title TEXT,
                description TEXT,
                content TEXT NOT NULL,
                hashtags TEXT,
                media_urls TEXT,
                scheduled_time DATETIME,
                posted_time DATETIME,
                status TEXT DEFAULT 'draft',
                engagement_score REAL DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Content topics/categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS content_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT UNIQUE NOT NULL,
                keywords TEXT,
                engagement_rate REAL DEFAULT 0,
                last_used DATETIME
            )
        """)
        
        # Trending topics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trending_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                platform TEXT NOT NULL,
                trend_score REAL NOT NULL,
                volume INTEGER DEFAULT 0,
                sentiment REAL DEFAULT 0,
                discovered_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def generate_content_ideas(self, topic: str, platform: str = "general", count: int = 5) -> List[Dict]:
        """Generate content ideas using AI"""
        if not self.openai_client:
            logger.warning("OpenAI API key not provided. Using fallback content generation.")
            return self._generate_fallback_content(topic, platform, count)
        
        try:
            prompt = f"""
            Generate {count} engaging social media content ideas for the topic "{topic}" 
            optimized for {platform}. For each idea, provide:
            1. Title/Hook
            2. Main content/description
            3. Relevant hashtags
            4. Content type (text, image, video, poll, etc.)
            5. Best posting time suggestion
            
            Focus on creating engaging, shareable content that drives interaction.
            Format as JSON array.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a social media content expert specializing in viral, engaging content creation."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            content_ideas = json.loads(response.choices[0].message.content)
            
            # Store generated content in database
            self._store_content_ideas(content_ideas, topic, platform)
            
            return content_ideas
            
        except Exception as e:
            logger.error(f"Error generating content with AI: {e}")
            return self._generate_fallback_content(topic, platform, count)
    
    def _generate_fallback_content(self, topic: str, platform: str, count: int) -> List[Dict]:
        """Fallback content generation without AI"""
        templates = [
            {
                "title": f"Did you know? {topic} facts that will surprise you!",
                "content": f"Share interesting facts and insights about {topic}. Engage your audience with surprising information.",
                "hashtags": f"#{topic.replace(' ', '')} #DidYouKnow #Facts #Interesting",
                "content_type": "text",
                "best_posting_time": "2:00 PM"
            },
            {
                "title": f"Tips and tricks for {topic}",
                "content": f"Share practical tips and actionable advice related to {topic}. Help your audience solve problems.",
                "hashtags": f"#{topic.replace(' ', '')} #Tips #HowTo #Helpful",
                "content_type": "image",
                "best_posting_time": "10:00 AM"
            },
            {
                "title": f"What's your take on {topic}?",
                "content": f"Start a conversation about {topic}. Ask your audience for their opinions and experiences.",
                "hashtags": f"#{topic.replace(' ', '')} #Discussion #Community #YourTake",
                "content_type": "poll",
                "best_posting_time": "7:00 PM"
            },
            {
                "title": f"Behind the scenes: {topic}",
                "content": f"Give your audience a behind-the-scenes look at {topic}. Show the process, the people, the story.",
                "hashtags": f"#{topic.replace(' ', '')} #BehindTheScenes #Story #Process",
                "content_type": "video",
                "best_posting_time": "6:00 PM"
            },
            {
                "title": f"Trending now: {topic}",
                "content": f"Jump on current trends related to {topic}. Stay relevant and timely with your content.",
                "hashtags": f"#{topic.replace(' ', '')} #Trending #Current #Relevant",
                "content_type": "text",
                "best_posting_time": "12:00 PM"
            }
        ]
        
        return templates[:count]
    
    def _store_content_ideas(self, content_ideas: List[Dict], topic: str, platform: str):
        """Store generated content ideas in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for idea in content_ideas:
            cursor.execute("""
                INSERT INTO content (platform, content_type, title, content, hashtags, status)
                VALUES (?, ?, ?, ?, ?, 'draft')
            """, (
                platform,
                idea.get('content_type', 'text'),
                idea.get('title', ''),
                idea.get('content', ''),
                idea.get('hashtags', '')
            ))
        
        # Update topic usage
        cursor.execute("""
            INSERT OR REPLACE INTO content_topics (topic, last_used)
            VALUES (?, ?)
        """, (topic, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def curate_trending_content(self, platform: str = "general") -> List[Dict]:
        """Curate content based on trending topics"""
        trending_topics = self.get_trending_topics(platform)
        curated_content = []
        
        for topic in trending_topics[:3]:  # Focus on top 3 trending topics
            content_ideas = self.generate_content_ideas(topic['topic'], platform, 2)
            curated_content.extend(content_ideas)
        
        return curated_content
    
    def get_trending_topics(self, platform: str = "general") -> List[Dict]:
        """Get trending topics (placeholder - would integrate with real APIs)"""
        # In a real implementation, this would connect to:
        # - Twitter API for trending hashtags
        # - Google Trends API
        # - Reddit API for trending subreddits
        # - Facebook/Instagram insights
        
        mock_trending = [
            {"topic": "artificial intelligence", "trend_score": 95, "volume": 15000},
            {"topic": "sustainability", "trend_score": 88, "volume": 12000},
            {"topic": "remote work", "trend_score": 82, "volume": 8500},
            {"topic": "digital marketing", "trend_score": 78, "volume": 7200},
            {"topic": "productivity tips", "trend_score": 75, "volume": 6800}
        ]
        
        # Store in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for trend in mock_trending:
            cursor.execute("""
                INSERT OR REPLACE INTO trending_topics (topic, platform, trend_score, volume)
                VALUES (?, ?, ?, ?)
            """, (trend['topic'], platform, trend['trend_score'], trend['volume']))
        
        conn.commit()
        conn.close()
        
        return mock_trending
    
    def optimize_hashtags(self, content: str, platform: str = "general", max_hashtags: int = 10) -> List[str]:
        """Generate optimized hashtags for content"""
        if not self.openai_client:
            return self._generate_fallback_hashtags(content, max_hashtags)
        
        try:
            prompt = f"""
            Generate {max_hashtags} optimized hashtags for this social media content on {platform}:
            "{content}"
            
            Focus on:
            1. Relevant trending hashtags
            2. Niche-specific tags
            3. Community hashtags
            4. Mix of popular and less competitive tags
            
            Return as a simple list of hashtags without the # symbol.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a social media hashtag expert who maximizes reach and engagement."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            
            hashtags = response.choices[0].message.content.strip().split('\n')
            return [tag.strip().replace('#', '') for tag in hashtags if tag.strip()]
            
        except Exception as e:
            logger.error(f"Error generating hashtags: {e}")
            return self._generate_fallback_hashtags(content, max_hashtags)
    
    def _generate_fallback_hashtags(self, content: str, max_hashtags: int) -> List[str]:
        """Generate basic hashtags without AI"""
        words = content.lower().split()
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'a', 'an'}
        
        potential_hashtags = [word for word in words if len(word) > 3 and word not in common_words]
        
        # Add some generic engaging hashtags
        generic_hashtags = ['motivation', 'inspiration', 'tips', 'success', 'growth', 'trending', 'viral', 'engagement']
        
        all_hashtags = potential_hashtags[:5] + generic_hashtags[:5]
        return all_hashtags[:max_hashtags]
    
    def schedule_content(self, content_id: int, scheduled_time: datetime) -> bool:
        """Schedule content for posting"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE content 
                SET scheduled_time = ?, status = 'scheduled'
                WHERE id = ?
            """, (scheduled_time, content_id))
            
            conn.commit()
            logger.info(f"Content {content_id} scheduled for {scheduled_time}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling content: {e}")
            return False
        finally:
            conn.close()
    
    def get_content_calendar(self, days_ahead: int = 7) -> List[Dict]:
        """Get scheduled content for the next few days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        end_date = datetime.now() + timedelta(days=days_ahead)
        
        cursor.execute("""
            SELECT id, platform, title, content, hashtags, scheduled_time, status
            FROM content
            WHERE scheduled_time BETWEEN ? AND ?
            ORDER BY scheduled_time
        """, (datetime.now(), end_date))
        
        content_calendar = []
        for row in cursor.fetchall():
            content_calendar.append({
                'id': row[0],
                'platform': row[1],
                'title': row[2],
                'content': row[3],
                'hashtags': row[4],
                'scheduled_time': row[5],
                'status': row[6]
            })
        
        conn.close()
        return content_calendar
    
    def analyze_content_performance(self) -> Dict:
        """Analyze content performance metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get performance metrics
        cursor.execute("""
            SELECT 
                platform,
                content_type,
                AVG(engagement_score) as avg_engagement,
                COUNT(*) as total_posts
            FROM content
            WHERE status = 'posted' AND engagement_score > 0
            GROUP BY platform, content_type
        """)
        
        performance_data = {}
        for row in cursor.fetchall():
            platform = row[0]
            if platform not in performance_data:
                performance_data[platform] = {}
            
            performance_data[platform][row[1]] = {
                'avg_engagement': row[2],
                'total_posts': row[3]
            }
        
        conn.close()
        return performance_data


# Example usage and testing
if __name__ == "__main__":
    # Initialize the content curator
    curator = ContentCurator()
    
    # Generate content ideas
    print("Generating content ideas for 'artificial intelligence'...")
    ideas = curator.generate_content_ideas("artificial intelligence", "twitter", 3)
    
    for i, idea in enumerate(ideas, 1):
        print(f"\nIdea {i}:")
        print(f"Title: {idea.get('title', 'N/A')}")
        print(f"Content: {idea.get('content', 'N/A')}")
        print(f"Hashtags: {idea.get('hashtags', 'N/A')}")
        print(f"Type: {idea.get('content_type', 'N/A')}")
    
    # Get trending topics
    print("\n" + "="*50)
    print("Trending topics:")
    trending = curator.get_trending_topics()
    for topic in trending:
        print(f"- {topic['topic']} (Score: {topic['trend_score']})")
    
    # Generate hashtags
    print("\n" + "="*50)
    sample_content = "Just launched our new AI-powered productivity tool! It helps automate daily tasks and boost efficiency."
    hashtags = curator.optimize_hashtags(sample_content, "linkedin", 8)
    print(f"Optimized hashtags for sample content:")
    print(" ".join([f"#{tag}" for tag in hashtags]))
