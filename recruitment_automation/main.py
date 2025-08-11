import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import json
import os
import sys
from typing import List, Dict, Any
import hashlib

# Add the parent directory to sys.path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recruitment_automation.resume_screener import ResumeScreener
from recruitment_automation.interview_scheduler import InterviewScheduler
from recruitment_automation.candidate_assessment import CandidateAssessment

class RecruitmentAutomation:
    """Main recruitment automation system"""
    
    def __init__(self):
        self.db_path = "recruitment.db"
        self.resume_screener = ResumeScreener()
        self.interview_scheduler = InterviewScheduler()
        self.candidate_assessment = CandidateAssessment()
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
                    "Job Postings",
                    "Resume Screening",
                    "Interview Scheduling", 
                    "Candidate Assessment"
                ]
            )
        
        # Route to different pages
        if page == "Job Postings":
            self.show_job_postings()
        elif page == "Resume Screening":
            self.show_resume_screening()
        elif page == "Interview Scheduling":
            self.show_interview_scheduling()
        elif page == "Candidate Assessment":
            self.show_candidate_assessment()
    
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
            st.info("No candidates selected.")
    
    # Helper methods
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
        
if __name__ == "__main__":
    recruitment_system = RecruitmentAutomation()
    recruitment_system.run_dashboard()
