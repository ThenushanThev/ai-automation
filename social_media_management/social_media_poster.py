"""
Social Media Posting Automation
Automated posting to various social media platforms
"""

import tweepy
import facebook
import requests
import json
import schedule
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import sqlite3
from pathlib import Path
import base64
from io import BytesIO
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SocialMediaPoster:
    def __init__(self, platform_configs: Dict[str, Dict] = None):
        """
        Initialize social media poster with platform configurations
        
        platform_configs example:
        {
            'twitter': {
                'api_key': 'your_api_key',
                'api_secret': 'your_api_secret',
                'access_token': 'your_access_token',
                'access_token_secret': 'your_access_token_secret'
            },
            'facebook': {
                'access_token': 'your_page_access_token',
                'page_id': 'your_page_id'
            },
            'instagram': {
                'access_token': 'your_access_token',
                'account_id': 'your_account_id'
            },
            'linkedin': {
                'access_token': 'your_access_token',
                'company_id': 'your_company_id'  # optional for company pages
            }
        }
        """
        self.platform_configs = platform_configs or {}
        self.db_path = Path(__file__).parent / "social_media.db"
        
        # Initialize platform clients
        self.twitter_client = None
        self.facebook_client = None
        self.platforms = {}
        
        self._initialize_platforms()
        self._setup_scheduler()
    
    def _initialize_platforms(self):
        """Initialize platform-specific clients"""
        if 'twitter' in self.platform_configs:
            try:
                config = self.platform_configs['twitter']
                auth = tweepy.OAuthHandler(config['api_key'], config['api_secret'])
                auth.set_access_token(config['access_token'], config['access_token_secret'])
                self.twitter_client = tweepy.API(auth)
                self.platforms['twitter'] = True
                logger.info("Twitter client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Twitter client: {e}")
        
        if 'facebook' in self.platform_configs:
            try:
                config = self.platform_configs['facebook']
                self.facebook_client = facebook.GraphAPI(access_token=config['access_token'])
                self.platforms['facebook'] = True
                logger.info("Facebook client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Facebook client: {e}")
        
        # For other platforms, we'll use direct API calls
        if 'instagram' in self.platform_configs:
            self.platforms['instagram'] = True
        
        if 'linkedin' in self.platform_configs:
            self.platforms['linkedin'] = True
    
    def _setup_scheduler(self):
        """Setup scheduled posting"""
        schedule.every(10).minutes.do(self._check_scheduled_posts)
        logger.info("Scheduler setup complete - checking for posts every 10 minutes")
    
    def post_to_twitter(self, content: str, media_paths: List[str] = None, hashtags: str = "") -> Dict:
        """Post content to Twitter"""
        if not self.twitter_client:
            return {"success": False, "error": "Twitter client not initialized"}
        
        try:
            full_content = f"{content} {hashtags}".strip()
            
            # Handle media uploads
            media_ids = []
            if media_paths:
                for media_path in media_paths:
                    if Path(media_path).exists():
                        media = self.twitter_client.media_upload(media_path)
                        media_ids.append(media.media_id)
            
            # Post tweet
            if media_ids:
                tweet = self.twitter_client.update_status(
                    status=full_content,
                    media_ids=media_ids
                )
            else:
                tweet = self.twitter_client.update_status(status=full_content)
            
            logger.info(f"Successfully posted to Twitter: {tweet.id}")
            return {
                "success": True,
                "post_id": tweet.id,
                "url": f"https://twitter.com/user/status/{tweet.id}",
                "platform": "twitter"
            }
            
        except Exception as e:
            logger.error(f"Error posting to Twitter: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_facebook(self, content: str, media_paths: List[str] = None, hashtags: str = "") -> Dict:
        """Post content to Facebook"""
        if not self.facebook_client:
            return {"success": False, "error": "Facebook client not initialized"}
        
        try:
            config = self.platform_configs['facebook']
            page_id = config['page_id']
            full_content = f"{content} {hashtags}".strip()
            
            post_data = {"message": full_content}
            
            # Handle media uploads
            if media_paths and media_paths[0]:
                # For simplicity, handle one image
                media_path = media_paths[0]
                if Path(media_path).exists():
                    with open(media_path, 'rb') as f:
                        photo = self.facebook_client.put_photo(
                            image=f,
                            message=full_content,
                            album_path=f"{page_id}/photos"
                        )
                    
                    logger.info(f"Successfully posted photo to Facebook: {photo['id']}")
                    return {
                        "success": True,
                        "post_id": photo['id'],
                        "platform": "facebook"
                    }
            
            # Text-only post
            post = self.facebook_client.put_object(
                parent_object=page_id,
                connection_name='feed',
                **post_data
            )
            
            logger.info(f"Successfully posted to Facebook: {post['id']}")
            return {
                "success": True,
                "post_id": post['id'],
                "platform": "facebook"
            }
            
        except Exception as e:
            logger.error(f"Error posting to Facebook: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_instagram(self, content: str, media_paths: List[str] = None, hashtags: str = "") -> Dict:
        """Post content to Instagram (requires media)"""
        if 'instagram' not in self.platform_configs:
            return {"success": False, "error": "Instagram not configured"}
        
        if not media_paths or not media_paths[0]:
            return {"success": False, "error": "Instagram requires media (image/video)"}
        
        try:
            config = self.platform_configs['instagram']
            access_token = config['access_token']
            account_id = config['account_id']
            
            media_path = media_paths[0]
            if not Path(media_path).exists():
                return {"success": False, "error": "Media file not found"}
            
            full_content = f"{content} {hashtags}".strip()
            
            # Step 1: Create media container
            container_url = f"https://graph.facebook.com/v18.0/{account_id}/media"
            
            # Determine if it's an image or video
            file_extension = Path(media_path).suffix.lower()
            is_video = file_extension in ['.mp4', '.mov', '.avi']
            
            container_data = {
                'access_token': access_token,
                'caption': full_content,
            }
            
            if is_video:
                container_data['media_type'] = 'VIDEO'
                container_data['video_url'] = media_path  # Would need to upload to accessible URL first
            else:
                container_data['image_url'] = media_path  # Would need to upload to accessible URL first
            
            # For demo purposes, we'll simulate the response
            logger.info(f"Would post to Instagram with content: {full_content}")
            return {
                "success": True,
                "post_id": f"instagram_demo_{datetime.now().timestamp()}",
                "platform": "instagram",
                "note": "Demo mode - would require actual image URL for real posting"
            }
            
        except Exception as e:
            logger.error(f"Error posting to Instagram: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_linkedin(self, content: str, media_paths: List[str] = None, hashtags: str = "") -> Dict:
        """Post content to LinkedIn"""
        if 'linkedin' not in self.platform_configs:
            return {"success": False, "error": "LinkedIn not configured"}
        
        try:
            config = self.platform_configs['linkedin']
            access_token = config['access_token']
            full_content = f"{content} {hashtags}".strip()
            
            # LinkedIn API endpoint
            url = "https://api.linkedin.com/v2/ugcPosts"
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json',
                'X-Restli-Protocol-Version': '2.0.0'
            }
            
            # Basic text post
            post_data = {
                "author": f"urn:li:person:{config.get('person_id', 'demo')}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": full_content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            # For demo purposes, we'll simulate the response
            logger.info(f"Would post to LinkedIn with content: {full_content}")
            return {
                "success": True,
                "post_id": f"linkedin_demo_{datetime.now().timestamp()}",
                "platform": "linkedin",
                "note": "Demo mode - would require actual API call for real posting"
            }
            
        except Exception as e:
            logger.error(f"Error posting to LinkedIn: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_multiple_platforms(self, platforms: List[str], content: str, 
                                 media_paths: List[str] = None, hashtags: str = "") -> Dict:
        """Post content to multiple platforms simultaneously"""
        results = {}
        
        for platform in platforms:
            if platform == 'twitter':
                results[platform] = self.post_to_twitter(content, media_paths, hashtags)
            elif platform == 'facebook':
                results[platform] = self.post_to_facebook(content, media_paths, hashtags)
            elif platform == 'instagram':
                results[platform] = self.post_to_instagram(content, media_paths, hashtags)
            elif platform == 'linkedin':
                results[platform] = self.post_to_linkedin(content, media_paths, hashtags)
            else:
                results[platform] = {"success": False, "error": f"Platform {platform} not supported"}
        
        # Update database with posting results
        self._update_posting_results(results, content, hashtags)
        
        return results
    
    def schedule_post(self, platforms: List[str], content: str, scheduled_time: datetime,
                     media_paths: List[str] = None, hashtags: str = "") -> bool:
        """Schedule a post for future publishing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Store scheduled post
            cursor.execute("""
                INSERT INTO content (platform, content, hashtags, media_urls, scheduled_time, status)
                VALUES (?, ?, ?, ?, ?, 'scheduled')
            """, (
                ','.join(platforms),
                content,
                hashtags,
                ','.join(media_paths) if media_paths else '',
                scheduled_time
            ))
            
            conn.commit()
            logger.info(f"Post scheduled for {scheduled_time} on platforms: {', '.join(platforms)}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling post: {e}")
            return False
        finally:
            conn.close()
    
    def _check_scheduled_posts(self):
        """Check for and publish scheduled posts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now()
        
        # Get posts that should be published now
        cursor.execute("""
            SELECT id, platform, content, hashtags, media_urls
            FROM content
            WHERE status = 'scheduled' 
            AND scheduled_time <= ?
        """, (current_time,))
        
        posts_to_publish = cursor.fetchall()
        
        for post in posts_to_publish:
            post_id, platforms, content, hashtags, media_urls = post
            platform_list = platforms.split(',')
            media_list = media_urls.split(',') if media_urls else []
            
            # Publish the post
            results = self.post_to_multiple_platforms(platform_list, content, media_list, hashtags)
            
            # Update status
            success_platforms = [p for p, r in results.items() if r.get('success')]
            if success_platforms:
                cursor.execute("""
                    UPDATE content 
                    SET status = 'posted', posted_time = ?
                    WHERE id = ?
                """, (current_time, post_id))
                logger.info(f"Published scheduled post {post_id} to: {', '.join(success_platforms)}")
            else:
                cursor.execute("""
                    UPDATE content 
                    SET status = 'failed'
                    WHERE id = ?
                """, (post_id,))
                logger.error(f"Failed to publish scheduled post {post_id}")
        
        conn.commit()
        conn.close()
    
    def _update_posting_results(self, results: Dict, content: str, hashtags: str):
        """Update database with posting results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for platform, result in results.items():
            if result.get('success'):
                cursor.execute("""
                    INSERT INTO content (platform, content, hashtags, posted_time, status)
                    VALUES (?, ?, ?, ?, 'posted')
                """, (platform, content, hashtags, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_posting_analytics(self, days_back: int = 30) -> Dict:
        """Get posting analytics for the last N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        start_date = datetime.now() - timedelta(days=days_back)
        
        cursor.execute("""
            SELECT 
                platform,
                COUNT(*) as total_posts,
                AVG(engagement_score) as avg_engagement
            FROM content
            WHERE posted_time >= ? AND status = 'posted'
            GROUP BY platform
        """, (start_date,))
        
        analytics = {}
        for row in cursor.fetchall():
            analytics[row[0]] = {
                'total_posts': row[1],
                'avg_engagement': row[2] or 0
            }
        
        conn.close()
        return analytics
    
    def run_scheduler(self):
        """Run the posting scheduler (call this to start automated posting)"""
        logger.info("Starting social media posting scheduler...")
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute


# Example usage and demo
if __name__ == "__main__":
    # Demo configuration (replace with real credentials)
    demo_config = {
        'twitter': {
            'api_key': 'demo_key',
            'api_secret': 'demo_secret',
            'access_token': 'demo_token',
            'access_token_secret': 'demo_token_secret'
        },
        'facebook': {
            'access_token': 'demo_facebook_token',
            'page_id': 'demo_page_id'
        },
        'linkedin': {
            'access_token': 'demo_linkedin_token',
            'person_id': 'demo_person_id'
        }
    }
    
    # Initialize poster
    poster = SocialMediaPoster(demo_config)
    
    # Demo posting
    content = "🚀 Excited to share our latest AI automation tools! They're helping businesses save hours every day. #AI #Automation #Productivity"
    hashtags = "#TechInnovation #BusinessGrowth #DigitalTransformation"
    
    print("Demo: Posting to multiple platforms...")
    results = poster.post_to_multiple_platforms(
        platforms=['twitter', 'linkedin', 'facebook'],
        content=content,
        hashtags=hashtags
    )
    
    print("Posting Results:")
    for platform, result in results.items():
        status = "✅ Success" if result.get('success') else "❌ Failed"
        print(f"{platform}: {status}")
        if not result.get('success'):
            print(f"  Error: {result.get('error')}")
    
    # Demo scheduling
    future_time = datetime.now() + timedelta(hours=2)
    scheduled = poster.schedule_post(
        platforms=['twitter', 'linkedin'],
        content="Scheduled post: Tips for better productivity! 💡",
        scheduled_time=future_time,
        hashtags="#Productivity #Tips"
    )
    
    print(f"\nScheduled post for {future_time}: {'✅ Success' if scheduled else '❌ Failed'}")
    
    # Get analytics
    analytics = poster.get_posting_analytics(30)
    print("\nPosting Analytics (Last 30 days):")
    for platform, stats in analytics.items():
        print(f"{platform}: {stats['total_posts']} posts, avg engagement: {stats['avg_engagement']:.2f}")
