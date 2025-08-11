import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import json
import os
from typing import List, Dict, Any
import hashlib

from .resume_screener import ResumeScreener
from .interview_scheduler import InterviewScheduler
from .candidate_assessment import CandidateAssessment
from .application_tracker import ApplicationTracker

class RecruitmentAutomation:
    """Main recruitment automation system"""
    
    def __init__(self):
        self.db_path = "recruitment.db"
        self.resume_screener = ResumeScreener()
        self.interview_scheduler = InterviewScheduler()
        self.candidate_assessment = CandidateAssessment()
        self.application_tracker = ApplicationTracker()
        self.init_database()
    
    def init_database(self):
        """Initialize the recruitment database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_postings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                department TEXT,
                description TEXT,
                requirements TEXT,
                salary_range TEXT,
                location TEXT,
                posted_date DATE,
                deadline DATE,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                resume_path TEXT,
                cover_letter_path TEXT,
                application_date DATE,
                job_id INTEGER,
                status TEXT DEFAULT 'applied',
                ai_score REAL,
                notes TEXT,
                FOREIGN KEY (job_id) REFERENCES job_postings (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER,
                interviewer_email TEXT,
                scheduled_date DATETIME,
                interview_type TEXT,
                status TEXT DEFAULT 'scheduled',
                feedback TEXT,
                rating INTEGER,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER,
                assessment_type TEXT,
                questions TEXT,
                answers TEXT,
                score REAL,
                completed_date DATETIME,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def run_dashboard(self):
        """Main Streamlit dashboard for recruitment automation"""
        st.set_page_config(
            page_title="Recruitment Automation",
            page_icon="👥",
            layout="wide"
        )
        
        st.title("🤖 AI-Powered Recruitment Automation")
        st.markdown("Streamline your hiring process with automated resume screening, interview scheduling, and candidate assessments.")
        
        # Sidebar navigation
        with st.sidebar:
            st.header("Navigation")
            page = st.selectbox(
                "Select Module",
                [
                    "Dashboard",
                    "Job Postings",
                    "Resume Screening",
                    "Interview Scheduling", 
                    "Candidate Assessment",
                    "Application Tracking",
                    "Analytics"
                ]
            )
        
        # Route to different pages
        if page == "Dashboard":
            self.show_dashboard()
        elif page == "Job Postings":
            self.show_job_postings()
        elif page == "Resume Screening":
            self.show_resume_screening()
        elif page == "Interview Scheduling":
            self.show_interview_scheduling()
        elif page == "Candidate Assessment":
            self.show_candidate_assessment()
        elif page == "Application Tracking":
            self.show_application_tracking()
        elif page == "Analytics":
            self.show_analytics()
    
    def show_dashboard(self):
        """Main dashboard overview"""
        col1, col2, col3, col4 = st.columns(4)
        
        # Get statistics
        stats = self.get_recruitment_stats()
        
        with col1:
            st.metric("Active Job Postings", stats["active_jobs"])
        
        with col2:
            st.metric("Total Applications", stats["total_applications"])
        
        with col3:
            st.metric("Scheduled Interviews", stats["scheduled_interviews"])
        
        with col4:
            st.metric("Completed Assessments", stats["completed_assessments"])
        
        # Recent activity
        st.subheader("Recent Activity")
        recent_applications = self.get_recent_applications()
        if not recent_applications.empty:
            st.dataframe(recent_applications)
        else:
            st.info("No recent applications found.")
        
        # Quick actions
        st.subheader("Quick Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Screen New Resumes", use_container_width=True):
                st.switch_page("pages/resume_screening.py")
        
        with col2:
            if st.button("Schedule Interviews", use_container_width=True):
                st.switch_page("pages/interview_scheduling.py")
        
        with col3:
            if st.button("Create Assessment", use_container_width=True):
                st.switch_page("pages/candidate_assessment.py")
    
    def show_job_postings(self):
        """Job postings management"""
        st.header("Job Postings Management")
        
        tab1, tab2 = st.tabs(["View Jobs", "Create New Job"])
        
        with tab1:
            jobs = self.get_job_postings()
            if not jobs.empty:
                st.dataframe(jobs, use_container_width=True)
            else:
                st.info("No job postings found.")
        
        with tab2:
            with st.form("new_job_form"):
                st.subheader("Create New Job Posting")
                
                title = st.text_input("Job Title*")
                department = st.text_input("Department")
                description = st.text_area("Job Description*")
                requirements = st.text_area("Requirements*")
                salary_range = st.text_input("Salary Range")
                location = st.text_input("Location")
                deadline = st.date_input("Application Deadline")
                
                if st.form_submit_button("Create Job Posting"):
                    if title and description and requirements:
                        self.create_job_posting(
                            title, department, description, 
                            requirements, salary_range, location, deadline
                        )
                        st.success("Job posting created successfully!")
                        st.rerun()
                    else:
                        st.error("Please fill in all required fields.")
    
    def show_resume_screening(self):
        """Resume screening interface"""
        st.header("AI-Powered Resume Screening")
        
        # Job selection
        jobs = self.get_active_jobs()
        if jobs.empty:
            st.warning("No active job postings found. Please create a job posting first.")
            return
        
        job_options = {f"{row['title']} - {row['department']}": row['id'] 
                      for _, row in jobs.iterrows()}
        
        selected_job = st.selectbox("Select Job Posting", list(job_options.keys()))
        job_id = job_options[selected_job] if selected_job else None
        
        # Resume upload
        uploaded_files = st.file_uploader(
            "Upload Resumes (PDF/DOCX)", 
            type=["pdf", "docx"],
            accept_multiple_files=True
        )
        
        if uploaded_files and job_id:
            if st.button("Screen Resumes"):
                with st.spinner("Screening resumes..."):
                    results = []
                    
                    for file in uploaded_files:
                        # Save uploaded file
                        resume_path = f"recruitment_automation/resumes/{file.name}"
                        os.makedirs(os.path.dirname(resume_path), exist_ok=True)
                        
                        with open(resume_path, "wb") as f:
                            f.write(file.getbuffer())
                        
                        # Screen resume
                        result = self.resume_screener.screen_resume(
                            resume_path, job_id
                        )
                        results.append(result)
                        
                        # Save candidate info
                        self.save_candidate(result, job_id, resume_path)
                    
                    # Display results
                    st.subheader("Screening Results")
                    results_df = pd.DataFrame(results)
                    st.dataframe(results_df)
    
    def show_interview_scheduling(self):
        """Interview scheduling interface"""
        st.header("Interview Scheduling")
        
        # Get candidates ready for interview
        candidates = self.get_candidates_for_interview()
        
        if candidates.empty:
            st.info("No candidates ready for interviews.")
            return
        
        # Candidate selection
        candidate_options = {f"{row['name']} - {row['email']}": row['id'] 
                            for _, row in candidates.iterrows()}
        
        selected_candidate = st.selectbox("Select Candidate", list(candidate_options.keys()))
        candidate_id = candidate_options[selected_candidate] if selected_candidate else None
        
        if candidate_id:
            with st.form("schedule_interview"):
                st.subheader("Schedule Interview")
                
                interviewer_email = st.text_input("Interviewer Email*")
                interview_date = st.date_input("Interview Date")
                interview_time = st.time_input("Interview Time")
                interview_type = st.selectbox(
                    "Interview Type", 
                    ["Phone Screen", "Technical Interview", "HR Interview", "Final Round"]
                )
                
                if st.form_submit_button("Schedule Interview"):
                    if interviewer_email:
                        interview_datetime = datetime.combine(interview_date, interview_time)
                        
                        success = self.interview_scheduler.schedule_interview(
                            candidate_id, interviewer_email, 
                            interview_datetime, interview_type
                        )
                        
                        if success:
                            st.success("Interview scheduled successfully!")
                        else:
                            st.error("Failed to schedule interview.")
                    else:
                        st.error("Please fill in all required fields.")
        
        # Show scheduled interviews
        st.subheader("Scheduled Interviews")
        interviews = self.get_scheduled_interviews()
        if not interviews.empty:
            st.dataframe(interviews, use_container_width=True)
    
    def show_candidate_assessment(self):
        """Candidate assessment interface"""
        st.header("Candidate Assessment")
        
        # Get candidates
        candidates = self.get_candidates()
        
        if candidates.empty:
            st.info("No candidates found.")
            return
        
        candidate_options = {f"{row['name']} - {row['email']}": row['id'] 
                            for _, row in candidates.iterrows()}
        
        selected_candidate = st.selectbox("Select Candidate", list(candidate_options.keys()))
        candidate_id = candidate_options[selected_candidate] if selected_candidate else None
        
        if candidate_id:
            assessment_type = st.selectbox(
                "Assessment Type",
                ["Technical Skills", "Personality", "Cognitive Ability", "Custom"]
            )
            
            if st.button("Generate Assessment"):
                questions = self.candidate_assessment.generate_assessment(
                    candidate_id, assessment_type
                )
                
                st.subheader("Assessment Questions")
                with st.form("assessment_form"):
                    answers = []
                    for i, question in enumerate(questions):
                        st.write(f"**Question {i+1}:** {question}")
                        answer = st.text_area(f"Answer {i+1}", key=f"answer_{i}")
                        answers.append(answer)
                    
                    if st.form_submit_button("Submit Assessment"):
                        score = self.candidate_assessment.evaluate_assessment(
                            questions, answers, assessment_type
                        )
                        
                        self.save_assessment(candidate_id, assessment_type, 
                                           questions, answers, score)
                        
                        st.success(f"Assessment completed! Score: {score:.2f}/100")
    
    def show_application_tracking(self):
        """Application tracking interface"""
        st.header("Application Tracking")
        
        # Application status overview
        applications = self.application_tracker.get_all_applications()
        
        if not applications.empty:
            # Status distribution
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("All Applications")
                st.dataframe(applications, use_container_width=True)
            
            with col2:
                st.subheader("Status Distribution")
                status_counts = applications['status'].value_counts()
                st.bar_chart(status_counts)
            
            # Update application status
            st.subheader("Update Application Status")
            candidate_options = {f"{row['name']} - {row['email']}": row['id'] 
                                for _, row in applications.iterrows()}
            
            selected_candidate = st.selectbox("Select Candidate", list(candidate_options.keys()))
            
            if selected_candidate:
                candidate_id = candidate_options[selected_candidate]
                new_status = st.selectbox(
                    "New Status",
                    ["applied", "screening", "interview", "assessment", "offer", "hired", "rejected"]
                )
                notes = st.text_area("Notes")
                
                if st.button("Update Status"):
                    self.application_tracker.update_status(candidate_id, new_status, notes)
                    st.success("Status updated successfully!")
                    st.rerun()
        else:
            st.info("No applications found.")
    
    def show_analytics(self):
        """Analytics and reporting"""
        st.header("Recruitment Analytics")
        
        # Key metrics
        col1, col2, col3 = st.columns(3)
        
        analytics_data = self.get_analytics_data()
        
        with col1:
            st.metric("Avg. Time to Hire", f"{analytics_data['avg_time_to_hire']:.1f} days")
        
        with col2:
            st.metric("Interview Success Rate", f"{analytics_data['interview_success_rate']:.1f}%")
        
        with col3:
            st.metric("Assessment Avg. Score", f"{analytics_data['avg_assessment_score']:.1f}")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Applications by Month")
            monthly_apps = self.get_monthly_applications()
            if not monthly_apps.empty:
                st.line_chart(monthly_apps.set_index('month')['count'])
        
        with col2:
            st.subheader("Top Job Positions")
            top_jobs = self.get_top_job_applications()
            if not top_jobs.empty:
                st.bar_chart(top_jobs.set_index('title')['applications'])
    
    # Helper methods
    def get_recruitment_stats(self):
        """Get recruitment statistics"""
        conn = sqlite3.connect(self.db_path)
        
        stats = {}
        stats["active_jobs"] = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM job_postings WHERE status = 'active'", 
            conn
        ).iloc[0]['count']
        
        stats["total_applications"] = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM candidates", 
            conn
        ).iloc[0]['count']
        
        stats["scheduled_interviews"] = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM interviews WHERE status = 'scheduled'", 
            conn
        ).iloc[0]['count']
        
        stats["completed_assessments"] = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM assessments", 
            conn
        ).iloc[0]['count']
        
        conn.close()
        return stats
    
    def get_recent_applications(self):
        """Get recent applications"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT c.name, c.email, j.title, c.application_date, c.status
            FROM candidates c
            JOIN job_postings j ON c.job_id = j.id
            ORDER BY c.application_date DESC
            LIMIT 10
        '''
        recent_apps = pd.read_sql_query(query, conn)
        conn.close()
        return recent_apps
    
    def get_job_postings(self):
        """Get all job postings"""
        conn = sqlite3.connect(self.db_path)
        jobs = pd.read_sql_query("SELECT * FROM job_postings ORDER BY posted_date DESC", conn)
        conn.close()
        return jobs
    
    def get_active_jobs(self):
        """Get active job postings"""
        conn = sqlite3.connect(self.db_path)
        jobs = pd.read_sql_query(
            "SELECT * FROM job_postings WHERE status = 'active' ORDER BY posted_date DESC", 
            conn
        )
        conn.close()
        return jobs
    
    def create_job_posting(self, title, department, description, requirements, salary_range, location, deadline):
        """Create a new job posting"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO job_postings 
            (title, department, description, requirements, salary_range, location, posted_date, deadline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, department, description, requirements, salary_range, location, 
              datetime.now().date(), deadline))
        
        conn.commit()
        conn.close()
    
    def save_candidate(self, screening_result, job_id, resume_path):
        """Save candidate information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO candidates 
                (name, email, phone, resume_path, application_date, job_id, ai_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                screening_result.get('name', 'Unknown'),
                screening_result.get('email', ''),
                screening_result.get('phone', ''),
                resume_path,
                datetime.now().date(),
                job_id,
                screening_result.get('score', 0)
            ))
            conn.commit()
        except sqlite3.IntegrityError:
            # Email already exists, update the record
            cursor.execute('''
                UPDATE candidates 
                SET name = ?, phone = ?, resume_path = ?, ai_score = ?
                WHERE email = ?
            ''', (
                screening_result.get('name', 'Unknown'),
                screening_result.get('phone', ''),
                resume_path,
                screening_result.get('score', 0),
                screening_result.get('email', '')
            ))
            conn.commit()
        
        conn.close()
    
    def get_candidates_for_interview(self):
        """Get candidates ready for interview"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT c.id, c.name, c.email, j.title, c.ai_score
            FROM candidates c
            JOIN job_postings j ON c.job_id = j.id
            WHERE c.status IN ('applied', 'screening') AND c.ai_score > 70
            ORDER BY c.ai_score DESC
        '''
        candidates = pd.read_sql_query(query, conn)
        conn.close()
        return candidates
    
    def get_candidates(self):
        """Get all candidates"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT c.id, c.name, c.email, j.title, c.status, c.ai_score
            FROM candidates c
            JOIN job_postings j ON c.job_id = j.id
            ORDER BY c.application_date DESC
        '''
        candidates = pd.read_sql_query(query, conn)
        conn.close()
        return candidates
    
    def get_scheduled_interviews(self):
        """Get scheduled interviews"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT i.id, c.name, c.email, i.interviewer_email, 
                   i.scheduled_date, i.interview_type, i.status
            FROM interviews i
            JOIN candidates c ON i.candidate_id = c.id
            WHERE i.status = 'scheduled'
            ORDER BY i.scheduled_date ASC
        '''
        interviews = pd.read_sql_query(query, conn)
        conn.close()
        return interviews
    
    def save_assessment(self, candidate_id, assessment_type, questions, answers, score):
        """Save assessment results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO assessments 
            (candidate_id, assessment_type, questions, answers, score, completed_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (candidate_id, assessment_type, json.dumps(questions), 
              json.dumps(answers), score, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_analytics_data(self):
        """Get analytics data"""
        conn = sqlite3.connect(self.db_path)
        
        # Average time to hire (placeholder)
        avg_time_to_hire = 15.5
        
        # Interview success rate
        total_interviews = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM interviews", conn
        ).iloc[0]['count']
        
        successful_interviews = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM interviews WHERE status = 'completed'", conn
        ).iloc[0]['count']
        
        interview_success_rate = (successful_interviews / total_interviews * 100) if total_interviews > 0 else 0
        
        # Average assessment score
        avg_score_result = pd.read_sql_query(
            "SELECT AVG(score) as avg_score FROM assessments", conn
        )
        avg_assessment_score = avg_score_result.iloc[0]['avg_score'] if avg_score_result.iloc[0]['avg_score'] else 0
        
        conn.close()
        
        return {
            'avg_time_to_hire': avg_time_to_hire,
            'interview_success_rate': interview_success_rate,
            'avg_assessment_score': avg_assessment_score
        }
    
    def get_monthly_applications(self):
        """Get monthly application data"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT strftime('%Y-%m', application_date) as month, COUNT(*) as count
            FROM candidates
            GROUP BY strftime('%Y-%m', application_date)
            ORDER BY month
        '''
        monthly_apps = pd.read_sql_query(query, conn)
        conn.close()
        return monthly_apps
    
    def get_top_job_applications(self):
        """Get top job applications"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT j.title, COUNT(c.id) as applications
            FROM job_postings j
            LEFT JOIN candidates c ON j.id = c.job_id
            GROUP BY j.id, j.title
            ORDER BY applications DESC
            LIMIT 10
        '''
        top_jobs = pd.read_sql_query(query, conn)
        conn.close()
        return top_jobs

if __name__ == "__main__":
    recruitment_system = RecruitmentAutomation()
    recruitment_system.run_dashboard()
