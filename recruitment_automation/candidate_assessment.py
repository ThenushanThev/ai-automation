import sqlite3
import json
import random
from datetime import datetime
from typing import Dict, List, Any, Optional
import openai
from textblob import TextBlob
import re

class CandidateAssessment:
    """AI-powered candidate assessment system"""
    
    def __init__(self):
        self.db_path = "recruitment.db"
        
        # Predefined question banks
        self.question_banks = {
            'technical_skills': {
                'programming': [
                    "Explain the difference between procedural and object-oriented programming.",
                    "What is the time complexity of common sorting algorithms?",
                    "Describe how you would optimize a slow database query.",
                    "What are the principles of RESTful API design?",
                    "Explain the concept of version control and its importance.",
                    "How would you handle exceptions in your code?",
                    "What is the difference between unit testing and integration testing?",
                    "Describe the MVC architectural pattern.",
                    "How do you ensure code quality in a team environment?",
                    "What are design patterns and give examples of common ones?"
                ],
                'data_analysis': [
                    "How would you clean and prepare messy data for analysis?",
                    "Explain the difference between correlation and causation.",
                    "What statistical tests would you use to compare two groups?",
                    "How do you handle missing data in a dataset?",
                    "Describe the process of feature selection in machine learning.",
                    "What is overfitting and how do you prevent it?",
                    "How would you evaluate the performance of a predictive model?",
                    "Explain the difference between supervised and unsupervised learning.",
                    "What visualization techniques would you use for different types of data?",
                    "How do you ensure data privacy and security in your analysis?"
                ],
                'general': [
                    "How do you stay updated with new technologies?",
                    "Describe a challenging technical problem you solved.",
                    "How do you approach debugging a complex issue?",
                    "What factors do you consider when choosing a technology stack?",
                    "How do you prioritize technical debt vs new features?",
                    "Describe your experience with agile development methodologies.",
                    "How do you handle conflicting requirements from stakeholders?",
                    "What is your approach to documentation?",
                    "How do you ensure scalability in your solutions?",
                    "Describe a time when you had to learn a new technology quickly."
                ]
            },
            'personality': [
                "Describe a situation where you had to work with a difficult team member.",
                "How do you handle stress and pressure in the workplace?",
                "Tell me about a time you failed and what you learned from it.",
                "How do you prioritize your tasks when everything seems urgent?",
                "Describe a situation where you had to adapt to significant changes.",
                "How do you handle constructive criticism?",
                "Tell me about a time you went above and beyond in your role.",
                "How do you maintain work-life balance?",
                "Describe your ideal work environment.",
                "How do you handle conflicts with colleagues or supervisors?",
                "What motivates you in your career?",
                "How do you approach learning new skills?",
                "Describe a time when you had to take initiative.",
                "How do you handle multiple deadlines simultaneously?",
                "What does teamwork mean to you?"
            ],
            'cognitive_ability': [
                "If you have 8 balls and one is heavier than the others, how would you find it using a balance scale in minimum weighings?",
                "A company's revenue increased by 20% last year and 15% this year. What's the total percentage increase over two years?",
                "How many piano tuners are there in Chicago? (Explain your reasoning)",
                "You have a 3-gallon jug and a 5-gallon jug. How do you measure exactly 4 gallons?",
                "If it takes 5 machines 5 minutes to make 5 widgets, how long would it take 100 machines to make 100 widgets?",
                "A train leaves Station A at 60 mph, another leaves Station B (300 miles away) at 90 mph toward each other. When do they meet?",
                "How would you test if a light switch in a basement controls a light bulb on the second floor?",
                "What's the next number in the sequence: 2, 6, 12, 20, 30, ?",
                "How many golf balls can fit in a school bus?",
                "You have 1000 bottles of wine, one of which is poisoned. How do you find the poisoned bottle using minimum test subjects?"
            ],
            'leadership': [
                "Describe your leadership style and give an example of when you used it effectively.",
                "How do you motivate team members who are struggling with their performance?",
                "Tell me about a time you had to make a difficult decision that affected your team.",
                "How do you handle disagreements within your team?",
                "Describe a situation where you had to delegate important tasks.",
                "How do you build trust with your team members?",
                "Tell me about a time you had to lead through a crisis or major change.",
                "How do you provide feedback to team members?",
                "Describe your approach to developing team members' skills.",
                "How do you balance individual needs with team goals?"
            ]
        }
        
        # Assessment criteria and weights
        self.assessment_criteria = {
            'technical_skills': {
                'accuracy': 0.4,
                'depth': 0.3,
                'clarity': 0.2,
                'innovation': 0.1
            },
            'personality': {
                'self_awareness': 0.25,
                'emotional_intelligence': 0.25,
                'adaptability': 0.25,
                'communication': 0.25
            },
            'cognitive_ability': {
                'logical_reasoning': 0.4,
                'problem_solving': 0.3,
                'analytical_thinking': 0.3
            },
            'leadership': {
                'decision_making': 0.3,
                'people_management': 0.3,
                'strategic_thinking': 0.2,
                'communication': 0.2
            }
        }
    
    def get_candidate_info(self, candidate_id: int) -> Dict[str, Any]:
        """Get candidate information from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT c.name, c.email, j.title, j.requirements
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                WHERE c.id = ?
            """, (candidate_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'name': result[0],
                    'email': result[1],
                    'job_title': result[2],
                    'job_requirements': result[3]
                }
            return {}
            
        except Exception as e:
            print(f"Error getting candidate info: {e}")
            return {}
    
    def generate_assessment(self, candidate_id: int, assessment_type: str, 
                          num_questions: int = 5) -> List[str]:
        """Generate assessment questions based on type and candidate profile"""
        
        candidate_info = self.get_candidate_info(candidate_id)
        
        if assessment_type.lower() == 'technical skills':
            return self._generate_technical_questions(candidate_info, num_questions)
        elif assessment_type.lower() == 'personality':
            return self._generate_personality_questions(num_questions)
        elif assessment_type.lower() == 'cognitive ability':
            return self._generate_cognitive_questions(num_questions)
        elif assessment_type.lower() == 'leadership':
            return self._generate_leadership_questions(num_questions)
        elif assessment_type.lower() == 'custom':
            return self._generate_custom_questions(candidate_info, num_questions)
        else:
            return self._generate_general_questions(num_questions)
    
    def _generate_technical_questions(self, candidate_info: Dict, num_questions: int) -> List[str]:
        """Generate technical questions based on job requirements"""
        questions = []
        
        job_requirements = candidate_info.get('job_requirements', '').lower()
        
        # Determine question category based on job requirements
        if any(keyword in job_requirements for keyword in ['python', 'java', 'programming', 'software', 'developer']):
            questions.extend(random.sample(self.question_banks['technical_skills']['programming'], 
                                        min(num_questions, len(self.question_banks['technical_skills']['programming']))))
        elif any(keyword in job_requirements for keyword in ['data', 'analyst', 'statistics', 'machine learning']):
            questions.extend(random.sample(self.question_banks['technical_skills']['data_analysis'], 
                                        min(num_questions, len(self.question_banks['technical_skills']['data_analysis']))))
        else:
            questions.extend(random.sample(self.question_banks['technical_skills']['general'], 
                                        min(num_questions, len(self.question_banks['technical_skills']['general']))))
        
        # Fill remaining slots if needed
        while len(questions) < num_questions:
            all_technical = (self.question_banks['technical_skills']['programming'] + 
                           self.question_banks['technical_skills']['data_analysis'] + 
                           self.question_banks['technical_skills']['general'])
            remaining = [q for q in all_technical if q not in questions]
            if remaining:
                questions.append(random.choice(remaining))
            else:
                break
        
        return questions[:num_questions]
    
    def _generate_personality_questions(self, num_questions: int) -> List[str]:
        """Generate personality assessment questions"""
        return random.sample(self.question_banks['personality'], 
                           min(num_questions, len(self.question_banks['personality'])))
    
    def _generate_cognitive_questions(self, num_questions: int) -> List[str]:
        """Generate cognitive ability questions"""
        return random.sample(self.question_banks['cognitive_ability'], 
                           min(num_questions, len(self.question_banks['cognitive_ability'])))
    
    def _generate_leadership_questions(self, num_questions: int) -> List[str]:
        """Generate leadership assessment questions"""
        return random.sample(self.question_banks['leadership'], 
                           min(num_questions, len(self.question_banks['leadership'])))
    
    def _generate_custom_questions(self, candidate_info: Dict, num_questions: int) -> List[str]:
        """Generate custom questions based on specific job requirements"""
        job_title = candidate_info.get('job_title', '')
        job_requirements = candidate_info.get('job_requirements', '')
        
        # Mix different types of questions for custom assessment
        questions = []
        
        # Add technical questions (40%)
        tech_count = max(1, int(num_questions * 0.4))
        questions.extend(self._generate_technical_questions(candidate_info, tech_count))
        
        # Add personality questions (30%)
        personality_count = max(1, int(num_questions * 0.3))
        questions.extend(self._generate_personality_questions(personality_count))
        
        # Add cognitive questions (20%)
        cognitive_count = max(1, int(num_questions * 0.2))
        questions.extend(self._generate_cognitive_questions(cognitive_count))
        
        # Add leadership questions (10%) if applicable
        if 'manager' in job_title.lower() or 'lead' in job_title.lower():
            leadership_count = max(1, int(num_questions * 0.1))
            questions.extend(self._generate_leadership_questions(leadership_count))
        
        return questions[:num_questions]
    
    def _generate_general_questions(self, num_questions: int) -> List[str]:
        """Generate general assessment questions"""
        all_questions = (self.question_banks['personality'] + 
                        self.question_banks['cognitive_ability'][:5])  # Limited cognitive questions
        
        return random.sample(all_questions, min(num_questions, len(all_questions)))
    
    def evaluate_assessment(self, questions: List[str], answers: List[str], 
                          assessment_type: str) -> float:
        """Evaluate assessment answers and return a score"""
        
        if len(answers) != len(questions):
            return 0.0
        
        scores = []
        
        for i, (question, answer) in enumerate(zip(questions, answers)):
            if not answer or answer.strip() == "":
                scores.append(0)
                continue
            
            score = self._evaluate_single_answer(question, answer, assessment_type)
            scores.append(score)
        
        # Calculate weighted average
        total_score = sum(scores) / len(scores) if scores else 0
        return min(100, max(0, total_score))
    
    def _evaluate_single_answer(self, question: str, answer: str, assessment_type: str) -> float:
        """Evaluate a single answer"""
        
        # Basic scoring criteria
        score = 0
        
        # Length check (answers should be substantive)
        word_count = len(answer.split())
        if word_count < 10:
            score += 10  # Too short
        elif word_count < 50:
            score += 40  # Adequate length
        elif word_count < 150:
            score += 60  # Good length
        else:
            score += 40  # Too long might indicate lack of conciseness
        
        # Sentiment analysis (positive responses generally better)
        try:
            blob = TextBlob(answer)
            sentiment = blob.sentiment.polarity
            if sentiment > 0.1:
                score += 15  # Positive sentiment
            elif sentiment > -0.1:
                score += 10  # Neutral sentiment
            else:
                score += 5   # Negative sentiment (might be appropriate for some questions)
        except:
            score += 10
        
        # Check for specific keywords based on assessment type
        score += self._check_keywords(answer, assessment_type)
        
        # Check for structure and examples
        if any(phrase in answer.lower() for phrase in ['for example', 'such as', 'specifically', 'in particular']):
            score += 10  # Good use of examples
        
        if any(phrase in answer.lower() for phrase in ['first', 'second', 'finally', 'initially', 'then']):
            score += 5   # Good structure
        
        # Penalize generic answers
        if self._is_generic_answer(answer):
            score -= 10
        
        return min(100, max(0, score))
    
    def _check_keywords(self, answer: str, assessment_type: str) -> float:
        """Check for relevant keywords based on assessment type"""
        answer_lower = answer.lower()
        score = 0
        
        if assessment_type.lower() == 'technical skills':
            technical_keywords = [
                'algorithm', 'database', 'api', 'framework', 'testing',
                'optimization', 'security', 'scalability', 'performance',
                'debugging', 'version control', 'deployment', 'architecture'
            ]
            found_keywords = sum(1 for keyword in technical_keywords if keyword in answer_lower)
            score += min(15, found_keywords * 3)
            
        elif assessment_type.lower() == 'personality':
            personality_keywords = [
                'teamwork', 'communication', 'leadership', 'responsibility',
                'adaptability', 'problem solving', 'initiative', 'motivation',
                'collaboration', 'feedback', 'learning', 'growth'
            ]
            found_keywords = sum(1 for keyword in personality_keywords if keyword in answer_lower)
            score += min(15, found_keywords * 3)
            
        elif assessment_type.lower() == 'cognitive ability':
            cognitive_keywords = [
                'analyze', 'logic', 'reasoning', 'systematic', 'approach',
                'solution', 'method', 'strategy', 'process', 'steps'
            ]
            found_keywords = sum(1 for keyword in cognitive_keywords if keyword in answer_lower)
            score += min(15, found_keywords * 3)
            
        elif assessment_type.lower() == 'leadership':
            leadership_keywords = [
                'decision', 'team', 'vision', 'strategy', 'delegation',
                'motivation', 'influence', 'guidance', 'mentoring', 'development'
            ]
            found_keywords = sum(1 for keyword in leadership_keywords if keyword in answer_lower)
            score += min(15, found_keywords * 3)
        
        return score
    
    def _is_generic_answer(self, answer: str) -> bool:
        """Check if answer is too generic"""
        generic_phrases = [
            'i work hard', 'i am dedicated', 'i am a team player',
            'i am passionate', 'i love challenges', 'i am detail oriented',
            'i am results driven', 'i have good communication skills'
        ]
        
        answer_lower = answer.lower()
        generic_count = sum(1 for phrase in generic_phrases if phrase in answer_lower)
        
        return generic_count > 0 and len(answer.split()) < 30
    
    def generate_assessment_report(self, candidate_id: int, assessment_type: str,
                                 questions: List[str], answers: List[str], 
                                 overall_score: float) -> Dict[str, Any]:
        """Generate a comprehensive assessment report"""
        
        candidate_info = self.get_candidate_info(candidate_id)
        
        # Analyze individual answers
        answer_analysis = []
        for i, (question, answer) in enumerate(zip(questions, answers)):
            analysis = {
                'question_number': i + 1,
                'question': question,
                'answer': answer,
                'score': self._evaluate_single_answer(question, answer, assessment_type),
                'feedback': self._generate_answer_feedback(question, answer, assessment_type)
            }
            answer_analysis.append(analysis)
        
        # Overall assessment
        performance_level = self._get_performance_level(overall_score)
        recommendations = self._generate_recommendations(overall_score, assessment_type, answer_analysis)
        
        report = {
            'candidate_name': candidate_info.get('name', 'Unknown'),
            'candidate_email': candidate_info.get('email', ''),
            'job_title': candidate_info.get('job_title', ''),
            'assessment_type': assessment_type,
            'assessment_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'overall_score': overall_score,
            'performance_level': performance_level,
            'total_questions': len(questions),
            'answer_analysis': answer_analysis,
            'recommendations': recommendations,
            'next_steps': self._suggest_next_steps(overall_score, assessment_type)
        }
        
        return report
    
    def _generate_answer_feedback(self, question: str, answer: str, assessment_type: str) -> str:
        """Generate feedback for individual answers"""
        if not answer or answer.strip() == "":
            return "No answer provided. Consider elaborating on your thoughts and experiences."
        
        word_count = len(answer.split())
        feedback = []
        
        if word_count < 20:
            feedback.append("Consider providing more detail and examples to support your answer.")
        elif word_count > 200:
            feedback.append("Try to be more concise while maintaining key points.")
        else:
            feedback.append("Good response length.")
        
        # Check for examples
        if any(phrase in answer.lower() for phrase in ['for example', 'such as', 'specifically']):
            feedback.append("Excellent use of specific examples.")
        else:
            feedback.append("Consider adding specific examples to illustrate your points.")
        
        # Assessment type specific feedback
        if assessment_type.lower() == 'technical skills':
            if any(word in answer.lower() for word in ['algorithm', 'optimize', 'scale', 'test']):
                feedback.append("Good technical depth demonstrated.")
            else:
                feedback.append("Consider discussing technical approaches and methodologies.")
        
        elif assessment_type.lower() == 'personality':
            if any(word in answer.lower() for word in ['learned', 'grew', 'improved', 'developed']):
                feedback.append("Shows good self-awareness and growth mindset.")
            else:
                feedback.append("Consider reflecting on learning and growth from experiences.")
        
        return " ".join(feedback)
    
    def _get_performance_level(self, score: float) -> str:
        """Get performance level based on score"""
        if score >= 85:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 55:
            return "Average"
        elif score >= 40:
            return "Below Average"
        else:
            return "Poor"
    
    def _generate_recommendations(self, overall_score: float, assessment_type: str, 
                                answer_analysis: List[Dict]) -> List[str]:
        """Generate recommendations based on assessment results"""
        recommendations = []
        
        if overall_score >= 85:
            recommendations.append("Excellent candidate! Proceed to next stage of recruitment.")
            recommendations.append("Consider for senior-level positions or leadership roles.")
        elif overall_score >= 70:
            recommendations.append("Strong candidate with good potential.")
            recommendations.append("Consider for the position with possible mentoring support.")
        elif overall_score >= 55:
            recommendations.append("Average candidate. May benefit from additional training.")
            recommendations.append("Consider for junior positions with development opportunities.")
        else:
            recommendations.append("Candidate may not be suitable for current position.")
            recommendations.append("Consider alternative roles or suggest skill development.")
        
        # Assessment type specific recommendations
        if assessment_type.lower() == 'technical skills':
            if overall_score < 70:
                recommendations.append("Recommend technical skill assessment or training program.")
        elif assessment_type.lower() == 'leadership':
            if overall_score >= 75:
                recommendations.append("Shows strong leadership potential.")
            else:
                recommendations.append("May benefit from leadership development program.")
        
        return recommendations
    
    def _suggest_next_steps(self, overall_score: float, assessment_type: str) -> List[str]:
        """Suggest next steps in the recruitment process"""
        next_steps = []
        
        if overall_score >= 70:
            next_steps.append("Schedule follow-up interview")
            next_steps.append("Conduct reference checks")
            if assessment_type.lower() != 'technical skills':
                next_steps.append("Consider technical assessment if not already completed")
        elif overall_score >= 55:
            next_steps.append("Consider additional assessment or interview")
            next_steps.append("Evaluate for alternative positions")
        else:
            next_steps.append("Provide constructive feedback to candidate")
            next_steps.append("Consider candidate for future opportunities after development")
        
        return next_steps
    
    def save_assessment_result(self, candidate_id: int, assessment_type: str,
                             questions: List[str], answers: List[str], 
                             score: float, report: Dict[str, Any]) -> bool:
        """Save assessment results to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO assessments 
                (candidate_id, assessment_type, questions, answers, score, completed_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                candidate_id,
                assessment_type,
                json.dumps(questions),
                json.dumps(answers),
                score,
                datetime.now()
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error saving assessment result: {e}")
            return False
    
    def get_candidate_assessments(self, candidate_id: int) -> List[Dict[str, Any]]:
        """Get all assessments for a candidate"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, assessment_type, score, completed_date
                FROM assessments
                WHERE candidate_id = ?
                ORDER BY completed_date DESC
            """, (candidate_id,))
            
            assessments = cursor.fetchall()
            conn.close()
            
            result = []
            for assessment in assessments:
                result.append({
                    'id': assessment[0],
                    'assessment_type': assessment[1],
                    'score': assessment[2],
                    'completed_date': assessment[3]
                })
            
            return result
            
        except Exception as e:
            print(f"Error getting candidate assessments: {e}")
            return []
    
    def get_assessment_statistics(self) -> Dict[str, Any]:
        """Get assessment statistics across all candidates"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Overall statistics
            total_assessments = conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0]
            avg_score = conn.execute("SELECT AVG(score) FROM assessments").fetchone()[0] or 0
            
            # By assessment type
            type_stats = conn.execute("""
                SELECT assessment_type, COUNT(*), AVG(score), MAX(score), MIN(score)
                FROM assessments
                GROUP BY assessment_type
            """).fetchall()
            
            # Recent assessments
            recent_assessments = conn.execute("""
                SELECT c.name, a.assessment_type, a.score, a.completed_date
                FROM assessments a
                JOIN candidates c ON a.candidate_id = c.id
                ORDER BY a.completed_date DESC
                LIMIT 10
            """).fetchall()
            
            conn.close()
            
            return {
                'total_assessments': total_assessments,
                'average_score': round(avg_score, 2),
                'type_statistics': [
                    {
                        'type': stat[0],
                        'count': stat[1],
                        'avg_score': round(stat[2], 2),
                        'max_score': stat[3],
                        'min_score': stat[4]
                    }
                    for stat in type_stats
                ],
                'recent_assessments': [
                    {
                        'candidate_name': assessment[0],
                        'type': assessment[1],
                        'score': assessment[2],
                        'date': assessment[3]
                    }
                    for assessment in recent_assessments
                ]
            }
            
        except Exception as e:
            print(f"Error getting assessment statistics: {e}")
            return {}
