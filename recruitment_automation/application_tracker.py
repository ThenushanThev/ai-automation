import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json

class ApplicationTracker:
    """Application tracking and management system"""
    
    def __init__(self):
        self.db_path = "recruitment.db"
        
        # Application status workflow
        self.status_workflow = {
            'applied': ['screening', 'rejected'],
            'screening': ['interview', 'rejected'],
            'interview': ['assessment', 'offer', 'rejected'],
            'assessment': ['offer', 'rejected'],
            'offer': ['hired', 'declined'],
            'hired': [],
            'rejected': [],
            'declined': []
        }
        
        # Status descriptions
        self.status_descriptions = {
            'applied': 'Application received and under initial review',
            'screening': 'Resume screening and initial evaluation in progress',
            'interview': 'Interview scheduled or completed, awaiting feedback',
            'assessment': 'Technical/skill assessment in progress',
            'offer': 'Job offer extended, awaiting candidate response',
            'hired': 'Candidate accepted offer and hired',
            'rejected': 'Application rejected at this stage',
            'declined': 'Candidate declined the job offer'
        }
    
    def get_all_applications(self) -> pd.DataFrame:
        """Get all applications with job and status information"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = """
                SELECT 
                    c.id,
                    c.name,
                    c.email,
                    c.phone,
                    j.title as job_title,
                    j.department,
                    c.application_date,
                    c.status,
                    c.ai_score,
                    c.notes,
                    j.id as job_id
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                ORDER BY c.application_date DESC
            """
            
            applications = pd.read_sql_query(query, conn)
            conn.close()
            
            return applications
            
        except Exception as e:
            print(f"Error getting applications: {e}")
            return pd.DataFrame()
    
    def get_applications_by_status(self, status: str) -> pd.DataFrame:
        """Get applications filtered by status"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = """
                SELECT 
                    c.id,
                    c.name,
                    c.email,
                    j.title as job_title,
                    c.application_date,
                    c.ai_score,
                    c.notes
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                WHERE c.status = ?
                ORDER BY c.application_date DESC
            """
            
            applications = pd.read_sql_query(query, conn, params=(status,))
            conn.close()
            
            return applications
            
        except Exception as e:
            print(f"Error getting applications by status: {e}")
            return pd.DataFrame()
    
    def get_applications_by_job(self, job_id: int) -> pd.DataFrame:
        """Get applications for a specific job"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = """
                SELECT 
                    c.id,
                    c.name,
                    c.email,
                    c.phone,
                    c.application_date,
                    c.status,
                    c.ai_score,
                    c.notes
                FROM candidates c
                WHERE c.job_id = ?
                ORDER BY c.ai_score DESC, c.application_date DESC
            """
            
            applications = pd.read_sql_query(query, conn, params=(job_id,))
            conn.close()
            
            return applications
            
        except Exception as e:
            print(f"Error getting applications by job: {e}")
            return pd.DataFrame()
    
    def update_status(self, candidate_id: int, new_status: str, notes: str = "") -> bool:
        """Update application status with validation"""
        try:
            # Get current status
            current_status = self.get_candidate_status(candidate_id)
            
            if not current_status:
                return False
            
            # Validate status transition
            if new_status not in self.status_workflow.get(current_status, []):
                if new_status != current_status:  # Allow same status updates for notes
                    print(f"Invalid status transition from {current_status} to {new_status}")
                    return False
            
            # Update status in database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE candidates 
                SET status = ?, notes = ?
                WHERE id = ?
            """, (new_status, notes, candidate_id))
            
            # Log status change
            self.log_status_change(candidate_id, current_status, new_status, notes)
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error updating status: {e}")
            return False
    
    def get_candidate_status(self, candidate_id: int) -> Optional[str]:
        """Get current status of a candidate"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT status FROM candidates WHERE id = ?", (candidate_id,))
            result = cursor.fetchone()
            
            conn.close()
            
            return result[0] if result else None
            
        except Exception as e:
            print(f"Error getting candidate status: {e}")
            return None
    
    def log_status_change(self, candidate_id: int, old_status: str, new_status: str, notes: str = ""):
        """Log status changes for audit trail"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create status_log table if it doesn't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS status_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER,
                    old_status TEXT,
                    new_status TEXT,
                    change_date DATETIME,
                    notes TEXT,
                    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
                )
            """)
            
            cursor.execute("""
                INSERT INTO status_log 
                (candidate_id, old_status, new_status, change_date, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (candidate_id, old_status, new_status, datetime.now(), notes))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error logging status change: {e}")
    
    def get_status_history(self, candidate_id: int) -> List[Dict[str, Any]]:
        """Get status change history for a candidate"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = """
                SELECT old_status, new_status, change_date, notes
                FROM status_log
                WHERE candidate_id = ?
                ORDER BY change_date DESC
            """
            
            history = conn.execute(query, (candidate_id,)).fetchall()
            conn.close()
            
            return [
                {
                    'old_status': record[0],
                    'new_status': record[1],
                    'change_date': record[2],
                    'notes': record[3]
                }
                for record in history
            ]
            
        except Exception as e:
            print(f"Error getting status history: {e}")
            return []
    
    def get_pipeline_analytics(self) -> Dict[str, Any]:
        """Get recruitment pipeline analytics"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Status distribution
            status_dist = pd.read_sql_query("""
                SELECT status, COUNT(*) as count
                FROM candidates
                GROUP BY status
            """, conn)
            
            # Conversion rates
            total_applications = conn.execute("SELECT COUNT(*) FROM candidates").fetchone()[0]
            
            conversion_rates = {}
            for status in ['screening', 'interview', 'assessment', 'offer', 'hired']:
                count = conn.execute(
                    "SELECT COUNT(*) FROM candidates WHERE status = ?", (status,)
                ).fetchone()[0]
                conversion_rates[status] = (count / total_applications * 100) if total_applications > 0 else 0
            
            # Average time in each stage (placeholder - would need more detailed tracking)
            avg_time_per_stage = {
                'applied_to_screening': 2.5,
                'screening_to_interview': 3.2,
                'interview_to_assessment': 1.8,
                'assessment_to_offer': 2.1,
                'offer_to_hired': 5.3
            }
            
            # Applications by job
            apps_by_job = pd.read_sql_query("""
                SELECT j.title, COUNT(c.id) as applications
                FROM job_postings j
                LEFT JOIN candidates c ON j.id = c.job_id
                GROUP BY j.id, j.title
                ORDER BY applications DESC
            """, conn)
            
            # Applications over time
            apps_over_time = pd.read_sql_query("""
                SELECT DATE(application_date) as date, COUNT(*) as applications
                FROM candidates
                WHERE application_date >= date('now', '-30 days')
                GROUP BY DATE(application_date)
                ORDER BY date
            """, conn)
            
            # Top rejection reasons (would need additional tracking)
            rejection_reasons = {
                'Insufficient experience': 35,
                'Skills mismatch': 25,
                'Cultural fit concerns': 20,
                'Salary expectations': 15,
                'Other': 5
            }
            
            conn.close()
            
            return {
                'total_applications': total_applications,
                'status_distribution': status_dist.to_dict('records'),
                'conversion_rates': conversion_rates,
                'average_time_per_stage': avg_time_per_stage,
                'applications_by_job': apps_by_job.to_dict('records'),
                'applications_over_time': apps_over_time.to_dict('records'),
                'rejection_reasons': rejection_reasons
            }
            
        except Exception as e:
            print(f"Error getting pipeline analytics: {e}")
            return {}
    
    def get_recruiter_performance(self) -> Dict[str, Any]:
        """Get recruiter performance metrics (placeholder for future implementation)"""
        return {
            'total_hires': 15,
            'average_time_to_hire': 18.5,
            'offer_acceptance_rate': 78.5,
            'candidate_satisfaction': 4.2,
            'top_source_channels': {
                'LinkedIn': 40,
                'Company Website': 30,
                'Referrals': 20,
                'Job Boards': 10
            }
        }
    
    def bulk_update_status(self, candidate_ids: List[int], new_status: str, notes: str = "") -> Dict[str, int]:
        """Update status for multiple candidates"""
        results = {'success': 0, 'failed': 0}
        
        for candidate_id in candidate_ids:
            if self.update_status(candidate_id, new_status, notes):
                results['success'] += 1
            else:
                results['failed'] += 1
        
        return results
    
    def search_applications(self, search_criteria: Dict[str, Any]) -> pd.DataFrame:
        """Search applications based on various criteria"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Build dynamic query
            query = """
                SELECT 
                    c.id,
                    c.name,
                    c.email,
                    j.title as job_title,
                    j.department,
                    c.application_date,
                    c.status,
                    c.ai_score
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                WHERE 1=1
            """
            
            params = []
            
            # Add search conditions
            if 'name' in search_criteria and search_criteria['name']:
                query += " AND c.name LIKE ?"
                params.append(f"%{search_criteria['name']}%")
            
            if 'email' in search_criteria and search_criteria['email']:
                query += " AND c.email LIKE ?"
                params.append(f"%{search_criteria['email']}%")
            
            if 'job_title' in search_criteria and search_criteria['job_title']:
                query += " AND j.title LIKE ?"
                params.append(f"%{search_criteria['job_title']}%")
            
            if 'department' in search_criteria and search_criteria['department']:
                query += " AND j.department = ?"
                params.append(search_criteria['department'])
            
            if 'status' in search_criteria and search_criteria['status']:
                query += " AND c.status = ?"
                params.append(search_criteria['status'])
            
            if 'min_score' in search_criteria and search_criteria['min_score']:
                query += " AND c.ai_score >= ?"
                params.append(search_criteria['min_score'])
            
            if 'date_from' in search_criteria and search_criteria['date_from']:
                query += " AND c.application_date >= ?"
                params.append(search_criteria['date_from'])
            
            if 'date_to' in search_criteria and search_criteria['date_to']:
                query += " AND c.application_date <= ?"
                params.append(search_criteria['date_to'])
            
            query += " ORDER BY c.application_date DESC"
            
            applications = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            return applications
            
        except Exception as e:
            print(f"Error searching applications: {e}")
            return pd.DataFrame()
    
    def get_candidate_summary(self, candidate_id: int) -> Dict[str, Any]:
        """Get comprehensive summary for a candidate"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Basic candidate info
            candidate_query = """
                SELECT 
                    c.name, c.email, c.phone, c.application_date,
                    c.status, c.ai_score, c.notes, c.resume_path,
                    j.title as job_title, j.department
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                WHERE c.id = ?
            """
            
            candidate_info = conn.execute(candidate_query, (candidate_id,)).fetchone()
            
            if not candidate_info:
                conn.close()
                return {}
            
            # Interview history
            interview_query = """
                SELECT interview_type, scheduled_date, status, feedback, rating
                FROM interviews
                WHERE candidate_id = ?
                ORDER BY scheduled_date DESC
            """
            
            interviews = conn.execute(interview_query, (candidate_id,)).fetchall()
            
            # Assessment history
            assessment_query = """
                SELECT assessment_type, score, completed_date
                FROM assessments
                WHERE candidate_id = ?
                ORDER BY completed_date DESC
            """
            
            assessments = conn.execute(assessment_query, (candidate_id,)).fetchall()
            
            # Status history
            status_history = self.get_status_history(candidate_id)
            
            conn.close()
            
            return {
                'basic_info': {
                    'name': candidate_info[0],
                    'email': candidate_info[1],
                    'phone': candidate_info[2],
                    'application_date': candidate_info[3],
                    'current_status': candidate_info[4],
                    'ai_score': candidate_info[5],
                    'notes': candidate_info[6],
                    'resume_path': candidate_info[7],
                    'job_title': candidate_info[8],
                    'department': candidate_info[9]
                },
                'interviews': [
                    {
                        'type': interview[0],
                        'date': interview[1],
                        'status': interview[2],
                        'feedback': interview[3],
                        'rating': interview[4]
                    }
                    for interview in interviews
                ],
                'assessments': [
                    {
                        'type': assessment[0],
                        'score': assessment[1],
                        'date': assessment[2]
                    }
                    for assessment in assessments
                ],
                'status_history': status_history
            }
            
        except Exception as e:
            print(f"Error getting candidate summary: {e}")
            return {}
    
    def export_applications(self, status_filter: str = None, format: str = 'csv') -> str:
        """Export applications data"""
        try:
            if status_filter:
                applications = self.get_applications_by_status(status_filter)
            else:
                applications = self.get_all_applications()
            
            if applications.empty:
                return ""
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if format.lower() == 'csv':
                filename = f"recruitment_applications_{timestamp}.csv"
                applications.to_csv(filename, index=False)
            elif format.lower() == 'excel':
                filename = f"recruitment_applications_{timestamp}.xlsx"
                applications.to_excel(filename, index=False)
            else:
                return ""
            
            return filename
            
        except Exception as e:
            print(f"Error exporting applications: {e}")
            return ""
    
    def get_status_workflow_options(self, current_status: str) -> List[str]:
        """Get valid next status options for a given current status"""
        return self.status_workflow.get(current_status, [])
    
    def get_status_description(self, status: str) -> str:
        """Get description for a status"""
        return self.status_descriptions.get(status, "Unknown status")
    
    def get_overdue_applications(self, days_threshold: int = 7) -> pd.DataFrame:
        """Get applications that haven't been updated in specified days"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            
            query = """
                SELECT 
                    c.id,
                    c.name,
                    c.email,
                    j.title as job_title,
                    c.application_date,
                    c.status,
                    JULIANDAY('now') - JULIANDAY(c.application_date) as days_since_application
                FROM candidates c
                JOIN job_postings j ON c.job_id = j.id
                WHERE c.application_date <= ?
                AND c.status NOT IN ('hired', 'rejected', 'declined')
                ORDER BY c.application_date ASC
            """
            
            overdue = pd.read_sql_query(query, conn, params=(cutoff_date,))
            conn.close()
            
            return overdue
            
        except Exception as e:
            print(f"Error getting overdue applications: {e}")
            return pd.DataFrame()
