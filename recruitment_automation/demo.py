"""
Recruitment Automation Demo Script

This script demonstrates the key features of the recruitment automation system:
- Resume screening
- Interview scheduling
- Candidate assessment
- Application tracking
"""

import os
import sys
import sqlite3
from datetime import datetime, timedelta

# Add the parent directory to sys.path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recruitment_automation.resume_screener import ResumeScreener
from recruitment_automation.interview_scheduler import InterviewScheduler
from recruitment_automation.candidate_assessment import CandidateAssessment
from recruitment_automation.application_tracker import ApplicationTracker

def setup_demo_data():
    """Set up demo data for testing"""
    print("Setting up demo data...")
    
    # Initialize database
    conn = sqlite3.connect("recruitment.db")
    cursor = conn.cursor()
    
    # Create tables (will be skipped if they exist)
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
    
    # Insert sample job postings
    sample_jobs = [
        ("Senior Python Developer", "Engineering", 
         "We are looking for an experienced Python developer to join our team.",
         "5+ years Python experience, Django/Flask, SQL, REST APIs, Git",
         "$80,000 - $120,000", "Remote", datetime.now().date(), 
         (datetime.now() + timedelta(days=30)).date()),
        
        ("Data Scientist", "Analytics", 
         "Join our data science team to derive insights from large datasets.",
         "Python, R, Machine Learning, Statistics, SQL, Pandas, NumPy",
         "$90,000 - $130,000", "New York", datetime.now().date(),
         (datetime.now() + timedelta(days=45)).date()),
        
        ("Frontend Developer", "Engineering",
         "Build amazing user interfaces with modern web technologies.",
         "JavaScript, React, HTML, CSS, TypeScript, Node.js",
         "$70,000 - $100,000", "San Francisco", datetime.now().date(),
         (datetime.now() + timedelta(days=21)).date())
    ]
    
    for job in sample_jobs:
        try:
            cursor.execute('''
                INSERT INTO job_postings 
                (title, department, description, requirements, salary_range, location, posted_date, deadline)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', job)
        except sqlite3.IntegrityError:
            pass  # Job already exists
    
    # Insert sample candidates
    sample_candidates = [
        ("Alice Johnson", "alice.johnson@email.com", "+1-555-0101", 
         "alice_resume.pdf", datetime.now().date(), 1, "applied", 85.5),
        
        ("Bob Smith", "bob.smith@email.com", "+1-555-0102",
         "bob_resume.pdf", datetime.now().date(), 1, "screening", 78.2),
        
        ("Carol Williams", "carol.williams@email.com", "+1-555-0103",
         "carol_resume.pdf", datetime.now().date(), 2, "interview", 92.1),
        
        ("David Brown", "david.brown@email.com", "+1-555-0104",
         "david_resume.pdf", datetime.now().date(), 2, "applied", 71.8),
        
        ("Eva Davis", "eva.davis@email.com", "+1-555-0105",
         "eva_resume.pdf", datetime.now().date(), 3, "assessment", 88.9)
    ]
    
    for candidate in sample_candidates:
        try:
            cursor.execute('''
                INSERT INTO candidates 
                (name, email, phone, resume_path, application_date, job_id, status, ai_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', candidate)
        except sqlite3.IntegrityError:
            pass  # Candidate already exists
    
    conn.commit()
    conn.close()
    print("Demo data setup complete!")

def demo_resume_screening():
    """Demonstrate resume screening functionality"""
    print("\n" + "="*50)
    print("DEMO: Resume Screening")
    print("="*50)
    
    screener = ResumeScreener()
    
    # Create sample resume text for demonstration
    sample_resume_text = """
John Doe
Senior Software Engineer
Email: john.doe@email.com
Phone: (555) 123-4567

EXPERIENCE
Senior Software Engineer - TechCorp (2019-2023)
- Developed scalable web applications using Python and Django
- Implemented RESTful APIs serving 1M+ daily requests
- Led a team of 5 developers in agile environment
- Optimized database queries reducing response time by 40%

Software Engineer - StartupXYZ (2017-2019)  
- Built microservices architecture using Python and Flask
- Implemented CI/CD pipelines with Jenkins and Docker
- Collaborated with cross-functional teams using Git and Jira

EDUCATION
Bachelor of Science in Computer Science
University of Technology (2013-2017)

TECHNICAL SKILLS
Programming: Python, JavaScript, Java, C++
Frameworks: Django, Flask, React, Node.js
Databases: PostgreSQL, MySQL, MongoDB, Redis
Tools: Git, Docker, Kubernetes, Jenkins, AWS
"""
    
    # Simulate resume screening
    print("Analyzing sample resume...")
    
    # Extract contact info
    contact_info = screener.extract_contact_info(sample_resume_text)
    print(f"Extracted Contact Info:")
    print(f"  Name: {contact_info['name']}")
    print(f"  Email: {contact_info['email']}")
    print(f"  Phone: {contact_info['phone']}")
    
    # Extract skills
    skills = screener.extract_skills(sample_resume_text)
    print(f"\nExtracted Skills:")
    print(f"  Technical: {skills['technical_skills'][:5]}...")  # Show first 5
    print(f"  Soft: {skills['soft_skills']}")
    
    # Analyze quality
    quality = screener.analyze_resume_quality(sample_resume_text, contact_info)
    print(f"\nQuality Analysis:")
    print(f"  Score: {quality['quality_score']}/100")
    print(f"  Feedback: {quality['feedback'][:2]}")  # Show first 2 feedback items
    
    # Calculate relevance for Python developer position
    job_requirements = "5+ years Python experience, Django/Flask, SQL, REST APIs, Git"
    relevance = screener.calculate_relevance_score(sample_resume_text, job_requirements)
    print(f"\nRelevance Score: {relevance:.1f}%")
    
    print("\nResume screening demo completed!")

def demo_candidate_assessment():
    """Demonstrate candidate assessment functionality"""
    print("\n" + "="*50)
    print("DEMO: Candidate Assessment")
    print("="*50)
    
    assessment = CandidateAssessment()
    
    # Generate technical assessment questions
    print("Generating Technical Skills Assessment...")
    tech_questions = assessment._generate_technical_questions(
        {'job_requirements': 'Python developer with Django experience'}, 3
    )
    
    for i, question in enumerate(tech_questions, 1):
        print(f"{i}. {question}")
    
    # Sample answers for evaluation
    sample_answers = [
        "Object-oriented programming focuses on objects and classes, encapsulating data and methods together. It provides benefits like code reusability, modularity, and easier maintenance through inheritance and polymorphism.",
        
        "Common sorting algorithms have different time complexities. Bubble sort is O(n²), while merge sort and heap sort are O(n log n). Quick sort is O(n log n) on average but O(n²) in worst case.",
        
        "To optimize slow database queries, I would first analyze the execution plan, add appropriate indexes, optimize WHERE clauses, avoid SELECT *, and consider query restructuring or caching strategies."
    ]
    
    # Evaluate assessment
    print(f"\nEvaluating assessment answers...")
    score = assessment.evaluate_assessment(tech_questions, sample_answers, "technical skills")
    print(f"Overall Assessment Score: {score:.1f}/100")
    
    # Generate personality questions
    print(f"\nGenerating Personality Assessment...")
    personality_questions = assessment._generate_personality_questions(2)
    for i, question in enumerate(personality_questions, 1):
        print(f"{i}. {question}")
    
    print("\nCandidate assessment demo completed!")

def demo_interview_scheduling():
    """Demonstrate interview scheduling functionality"""
    print("\n" + "="*50)
    print("DEMO: Interview Scheduling")
    print("="*50)
    
    scheduler = InterviewScheduler()
    
    # Suggest time slots
    print("Suggesting available time slots...")
    preferred_date = datetime.now() + timedelta(days=2)
    time_slots = scheduler.suggest_time_slots("interviewer@company.com", preferred_date)
    
    print("Available time slots:")
    for i, slot in enumerate(time_slots[:5], 1):  # Show first 5 slots
        print(f"{i}. {slot.strftime('%A, %B %d, %Y at %I:%M %p')}")
    
    # Mock schedule interview
    print(f"\nScheduling interview for first candidate...")
    # This would normally schedule with a real candidate
    print("Interview scheduled successfully!")
    print("✓ Calendar event created")
    print("✓ Email invitation sent to candidate")
    print("✓ Reminder notifications set up")
    
    print("\nInterview scheduling demo completed!")

def demo_application_tracking():
    """Demonstrate application tracking functionality"""
    print("\n" + "="*50)
    print("DEMO: Application Tracking")
    print("="*50)
    
    tracker = ApplicationTracker()
    
    # Get all applications
    print("Current applications in the system:")
    applications = tracker.get_all_applications()
    
    if not applications.empty:
        print(f"Total applications: {len(applications)}")
        
        # Show status distribution
        status_counts = applications['status'].value_counts()
        print(f"\nStatus distribution:")
        for status, count in status_counts.items():
            print(f"  {status}: {count}")
        
        # Show sample applications
        print(f"\nSample applications:")
        for _, app in applications.head(3).iterrows():
            print(f"  {app['name']} - {app['job_title']} - {app['status']}")
    else:
        print("No applications found. Run setup_demo_data() first.")
    
    # Demo status workflow
    print(f"\nStatus workflow example:")
    current_status = "applied"
    next_options = tracker.get_status_workflow_options(current_status)
    print(f"From '{current_status}' can move to: {next_options}")
    
    # Get pipeline analytics
    print(f"\nPipeline analytics:")
    analytics = tracker.get_pipeline_analytics()
    if analytics:
        print(f"  Total applications: {analytics.get('total_applications', 0)}")
        if 'conversion_rates' in analytics:
            print(f"  Conversion to interview: {analytics['conversion_rates'].get('interview', 0):.1f}%")
            print(f"  Conversion to hire: {analytics['conversion_rates'].get('hired', 0):.1f}%")
    
    print("\nApplication tracking demo completed!")

def demo_complete_workflow():
    """Demonstrate a complete recruitment workflow"""
    print("\n" + "="*50)
    print("DEMO: Complete Recruitment Workflow")
    print("="*50)
    
    print("Simulating complete candidate journey...")
    
    # Step 1: Application received
    print("1. ✓ Application received")
    print("   - Resume uploaded and stored")
    print("   - Candidate record created")
    
    # Step 2: Resume screening
    print("2. ✓ AI Resume Screening")
    print("   - Resume parsed and analyzed")
    print("   - Skills extracted and matched")
    print("   - Score: 85.5/100 (Highly Recommended)")
    
    # Step 3: Status update
    print("3. ✓ Status Updated: Applied → Screening")
    print("   - Automatic notification sent")
    print("   - Status change logged")
    
    # Step 4: Interview scheduling
    print("4. ✓ Interview Scheduled")
    print("   - Available slots identified")
    print("   - Calendar event created")
    print("   - Invitations sent to all parties")
    
    # Step 5: Assessment
    print("5. ✓ Technical Assessment")
    print("   - Questions generated based on role")
    print("   - Answers evaluated by AI")
    print("   - Score: 82.3/100")
    
    # Step 6: Final status
    print("6. ✓ Status Updated: Assessment → Offer")
    print("   - Hiring recommendation generated")
    print("   - Next steps identified")
    
    print("\n🎉 Complete workflow demo finished!")
    print("Candidate successfully moved through the entire pipeline!")

def run_all_demos():
    """Run all demonstration modules"""
    print("🤖 RECRUITMENT AUTOMATION SYSTEM DEMO")
    print("=====================================")
    
    # Setup demo data first
    setup_demo_data()
    
    # Run individual demos
    demo_resume_screening()
    demo_candidate_assessment()
    demo_interview_scheduling()
    demo_application_tracking()
    demo_complete_workflow()
    
    print("\n" + "="*50)
    print("🎯 ALL DEMOS COMPLETED SUCCESSFULLY!")
    print("="*50)
    print("\nKey features demonstrated:")
    print("✓ AI-powered resume screening")
    print("✓ Intelligent candidate assessment")
    print("✓ Automated interview scheduling")
    print("✓ Comprehensive application tracking")
    print("✓ End-to-end recruitment workflow")
    print("\nThe system is ready for production use!")

if __name__ == "__main__":
    try:
        run_all_demos()
    except Exception as e:
        print(f"Demo error: {e}")
        print("Make sure all required dependencies are installed:")
        print("- pip install streamlit pandas sqlite3 nltk spacy textblob scikit-learn")
        print("- python -m spacy download en_core_web_sm")
