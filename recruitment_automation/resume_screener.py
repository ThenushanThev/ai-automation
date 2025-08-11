import os
import re
import PyPDF2
import docx
import nltk
import spacy
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import sqlite3
import json
from typing import Dict, List, Any

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
except:
    pass

class ResumeScreener:
    """AI-powered resume screening and analysis"""
    
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if spaCy model not installed
            self.nlp = None
        
        # Skills database
        self.technical_skills = [
            'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
            'html', 'css', 'react', 'angular', 'vue', 'node.js', 'express',
            'django', 'flask', 'spring', 'asp.net', 'laravel',
            'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'github', 'gitlab', 'jira', 'confluence',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch',
            'data science', 'analytics', 'tableau', 'power bi',
            'agile', 'scrum', 'devops', 'ci/cd'
        ]
        
        self.soft_skills = [
            'leadership', 'communication', 'teamwork', 'problem solving',
            'analytical thinking', 'creativity', 'adaptability', 'time management',
            'project management', 'customer service', 'negotiation',
            'presentation', 'mentoring', 'collaboration'
        ]
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error extracting text from DOCX: {e}")
            return ""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from resume file"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return self.extract_text_from_docx(file_path)
        else:
            return ""
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information from resume text"""
        contact_info = {
            'email': '',
            'phone': '',
            'name': ''
        }
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact_info['email'] = emails[0]
        
        # Extract phone number
        phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phones = re.findall(phone_pattern, text)
        if phones:
            contact_info['phone'] = ''.join(phones[0]) if isinstance(phones[0], tuple) else phones[0]
        
        # Extract name (first few words, likely to be name)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and len(line.split()) <= 4 and not any(char.isdigit() for char in line):
                if '@' not in line and not re.search(r'\b(resume|cv|curriculum)\b', line.lower()):
                    contact_info['name'] = line
                    break
        
        return contact_info
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract technical and soft skills from resume"""
        text_lower = text.lower()
        
        found_technical_skills = []
        found_soft_skills = []
        
        # Find technical skills
        for skill in self.technical_skills:
            if skill.lower() in text_lower:
                found_technical_skills.append(skill)
        
        # Find soft skills
        for skill in self.soft_skills:
            if skill.lower() in text_lower:
                found_soft_skills.append(skill)
        
        return {
            'technical_skills': found_technical_skills,
            'soft_skills': found_soft_skills
        }
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience from resume"""
        experience = []
        
        # Look for experience patterns
        experience_patterns = [
            r'(\d{4})\s*[-–]\s*(\d{4}|\w+)\s*[:\-]?\s*(.+?)(?=\d{4}|$)',
            r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|\w+)\s*[:\-]?\s*(.+?)(?=\w+\s+\d{4}|$)'
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
            for match in matches:
                if len(match) >= 3:
                    experience.append({
                        'start_date': match[0],
                        'end_date': match[1],
                        'description': match[2].strip()[:200]  # Limit description length
                    })
        
        return experience[:5]  # Return max 5 experiences
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education information from resume"""
        education = []
        
        # Common education keywords
        education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'degree', 'university',
            'college', 'institute', 'school', 'education', 'qualification'
        ]
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                # Extract year
                year_match = re.search(r'\b(19|20)\d{2}\b', line)
                year = year_match.group() if year_match else ''
                
                education.append({
                    'description': line.strip(),
                    'year': year
                })
        
        return education[:3]  # Return max 3 education entries
    
    def calculate_relevance_score(self, resume_text: str, job_requirements: str) -> float:
        """Calculate relevance score using TF-IDF similarity"""
        try:
            # Combine texts
            texts = [resume_text.lower(), job_requirements.lower()]
            
            # Create TF-IDF vectors
            vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
            tfidf_matrix = vectorizer.fit_transform(texts)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            
            return similarity[0][0] * 100  # Convert to percentage
        except Exception as e:
            print(f"Error calculating relevance score: {e}")
            return 0.0
    
    def analyze_resume_quality(self, text: str, contact_info: Dict) -> Dict[str, Any]:
        """Analyze overall resume quality"""
        quality_score = 0
        feedback = []
        
        # Check contact information
        if contact_info['email']:
            quality_score += 20
        else:
            feedback.append("Missing email address")
        
        if contact_info['phone']:
            quality_score += 10
        else:
            feedback.append("Missing phone number")
        
        if contact_info['name']:
            quality_score += 10
        else:
            feedback.append("Name not clearly identified")
        
        # Check resume length
        word_count = len(text.split())
        if 300 <= word_count <= 1000:
            quality_score += 20
            feedback.append("Good resume length")
        elif word_count < 300:
            quality_score += 5
            feedback.append("Resume might be too short")
        else:
            quality_score += 10
            feedback.append("Resume might be too long")
        
        # Check for keywords
        important_sections = ['experience', 'education', 'skills', 'work', 'project']
        found_sections = sum(1 for section in important_sections if section in text.lower())
        quality_score += (found_sections / len(important_sections)) * 20
        
        # Grammar and readability check
        try:
            blob = TextBlob(text)
            sentiment = blob.sentiment.polarity
            if sentiment >= 0:
                quality_score += 10
                feedback.append("Positive tone detected")
            else:
                quality_score += 5
                feedback.append("Consider more positive language")
        except:
            pass
        
        # Check for achievements (numbers, percentages)
        achievements = re.findall(r'\d+%|\$\d+|\d+\+', text)
        if achievements:
            quality_score += 10
            feedback.append("Quantified achievements found")
        else:
            feedback.append("Consider adding quantified achievements")
        
        return {
            'quality_score': min(quality_score, 100),
            'feedback': feedback
        }
    
    def get_job_requirements(self, job_id: int) -> str:
        """Get job requirements from database"""
        try:
            conn = sqlite3.connect("recruitment.db")
            cursor = conn.cursor()
            
            cursor.execute("SELECT requirements FROM job_postings WHERE id = ?", (job_id,))
            result = cursor.fetchone()
            
            conn.close()
            
            return result[0] if result else ""
        except Exception as e:
            print(f"Error getting job requirements: {e}")
            return ""
    
    def screen_resume(self, resume_path: str, job_id: int) -> Dict[str, Any]:
        """Main resume screening function"""
        # Extract text from resume
        resume_text = self.extract_text(resume_path)
        
        if not resume_text:
            return {
                'error': 'Could not extract text from resume',
                'score': 0
            }
        
        # Extract information
        contact_info = self.extract_contact_info(resume_text)
        skills = self.extract_skills(resume_text)
        experience = self.extract_experience(resume_text)
        education = self.extract_education(resume_text)
        
        # Get job requirements
        job_requirements = self.get_job_requirements(job_id)
        
        # Calculate scores
        relevance_score = self.calculate_relevance_score(resume_text, job_requirements)
        quality_analysis = self.analyze_resume_quality(resume_text, contact_info)
        
        # Calculate overall score
        overall_score = (relevance_score * 0.6) + (quality_analysis['quality_score'] * 0.4)
        
        # Generate recommendation
        if overall_score >= 80:
            recommendation = "Highly Recommended"
            recommendation_reason = "Excellent match for the position"
        elif overall_score >= 65:
            recommendation = "Recommended"
            recommendation_reason = "Good candidate worth interviewing"
        elif overall_score >= 50:
            recommendation = "Maybe"
            recommendation_reason = "Average candidate, consider if other options limited"
        else:
            recommendation = "Not Recommended"
            recommendation_reason = "Poor match for the position"
        
        return {
            'name': contact_info['name'],
            'email': contact_info['email'],
            'phone': contact_info['phone'],
            'technical_skills': skills['technical_skills'],
            'soft_skills': skills['soft_skills'],
            'experience': experience,
            'education': education,
            'relevance_score': round(relevance_score, 2),
            'quality_score': quality_analysis['quality_score'],
            'quality_feedback': quality_analysis['feedback'],
            'overall_score': round(overall_score, 2),
            'score': round(overall_score, 2),  # For compatibility
            'recommendation': recommendation,
            'recommendation_reason': recommendation_reason,
            'resume_path': resume_path
        }
    
    def batch_screen_resumes(self, resume_paths: List[str], job_id: int) -> List[Dict[str, Any]]:
        """Screen multiple resumes at once"""
        results = []
        
        for resume_path in resume_paths:
            try:
                result = self.screen_resume(resume_path, job_id)
                results.append(result)
            except Exception as e:
                results.append({
                    'error': f'Error processing {resume_path}: {str(e)}',
                    'score': 0,
                    'resume_path': resume_path
                })
        
        # Sort by score
        results.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        return results
    
    def get_screening_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics from screening results"""
        if not results:
            return {}
        
        valid_results = [r for r in results if 'score' in r and not r.get('error')]
        
        if not valid_results:
            return {}
        
        scores = [r['score'] for r in valid_results]
        
        return {
            'total_resumes': len(results),
            'valid_resumes': len(valid_results),
            'average_score': sum(scores) / len(scores),
            'highest_score': max(scores),
            'lowest_score': min(scores),
            'recommended_count': len([r for r in valid_results if r['score'] >= 65]),
            'top_skills': self._get_top_skills(valid_results)
        }
    
    def _get_top_skills(self, results: List[Dict[str, Any]]) -> List[str]:
        """Get most common skills across all resumes"""
        skill_counts = {}
        
        for result in results:
            for skill in result.get('technical_skills', []):
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        # Sort by frequency and return top 10
        sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        return [skill for skill, count in sorted_skills[:10]]
