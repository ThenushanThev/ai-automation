# Recruitment Automation System

An AI-powered recruitment automation platform that streamlines the entire hiring process from resume screening to final hiring decisions.

## Features

### 🔍 AI-Powered Resume Screening
- **Automatic Text Extraction**: Supports PDF and DOCX resume formats
- **Contact Information Parsing**: Extracts names, emails, and phone numbers
- **Skills Detection**: Identifies both technical and soft skills
- **Experience Analysis**: Parses work experience and education history
- **Quality Assessment**: Evaluates resume quality and provides feedback
- **Job Matching**: Calculates relevance scores against job requirements
- **Batch Processing**: Screen multiple resumes simultaneously

### 📅 Interview Scheduling
- **Availability Checking**: Integrates with Google Calendar
- **Time Slot Suggestions**: Recommends optimal interview times
- **Automated Invitations**: Sends email invitations to candidates and interviewers
- **Calendar Integration**: Creates calendar events with meeting links
- **Reminder System**: Automated reminders for upcoming interviews
- **Rescheduling Support**: Easy interview rescheduling with notifications

### 📝 Candidate Assessment
- **Dynamic Question Generation**: Creates assessments based on job requirements
- **Multiple Assessment Types**: 
  - Technical Skills
  - Personality & Behavioral
  - Cognitive Ability
  - Leadership Skills
  - Custom Assessments
- **AI-Powered Evaluation**: Intelligent scoring of candidate responses
- **Detailed Reporting**: Comprehensive assessment reports with recommendations
- **Performance Analytics**: Track assessment statistics and trends

### 📊 Application Tracking
- **Status Management**: Track candidates through the entire pipeline
- **Workflow Automation**: Automated status transitions and notifications
- **Search & Filtering**: Advanced search capabilities across applications
- **Analytics Dashboard**: Pipeline analytics and conversion rates
- **Audit Trail**: Complete history of all status changes
- **Bulk Operations**: Update multiple applications simultaneously

## Installation

### Prerequisites
```bash
# Install required Python packages
pip install streamlit pandas sqlite3 nltk spacy textblob scikit-learn
pip install PyPDF2 python-docx google-api-python-client google-auth-httplib2 google-auth-oauthlib

# Download spaCy language model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

### Optional Dependencies
```bash
# For OpenAI integration (enhanced assessments)
pip install openai

# For email functionality
pip install smtplib email

# For advanced document processing
pip install pymupdf
```

## Quick Start

### 1. Run the Demo
```bash
cd recruitment_automation
python demo.py
```

### 2. Launch the Web Application
```bash
streamlit run main.py
```

### 3. Access the Dashboard
Open your browser and navigate to `http://localhost:8501`

## Configuration

### Email Setup (Optional)
```python
from recruitment_automation.interview_scheduler import InterviewScheduler

scheduler = InterviewScheduler()
scheduler.setup_gmail_credentials("your-email@gmail.com", "your-app-password")
```

### Google Calendar Integration (Optional)
1. Create a Google Cloud Project
2. Enable the Google Calendar API
3. Download credentials.json
4. Place in the recruitment_automation directory

```python
scheduler.setup_google_calendar("credentials.json")
```

## Usage Examples

### Resume Screening
```python
from recruitment_automation.resume_screener import ResumeScreener

screener = ResumeScreener()

# Screen a single resume
result = screener.screen_resume("path/to/resume.pdf", job_id=1)
print(f"Candidate: {result['name']}")
print(f"Score: {result['score']}/100")
print(f"Recommendation: {result['recommendation']}")

# Batch screening
results = screener.batch_screen_resumes(["resume1.pdf", "resume2.pdf"], job_id=1)
```

### Interview Scheduling
```python
from recruitment_automation.interview_scheduler import InterviewScheduler
from datetime import datetime

scheduler = InterviewScheduler()

# Schedule an interview
success = scheduler.schedule_interview(
    candidate_id=1,
    interviewer_email="interviewer@company.com",
    interview_datetime=datetime(2024, 12, 15, 14, 0),
    interview_type="Technical Interview"
)
```

### Candidate Assessment
```python
from recruitment_automation.candidate_assessment import CandidateAssessment

assessment = CandidateAssessment()

# Generate assessment questions
questions = assessment.generate_assessment(
    candidate_id=1,
    assessment_type="technical skills",
    num_questions=5
)

# Evaluate responses
answers = ["Answer 1", "Answer 2", "Answer 3", "Answer 4", "Answer 5"]
score = assessment.evaluate_assessment(questions, answers, "technical skills")
```

### Application Tracking
```python
from recruitment_automation.application_tracker import ApplicationTracker

tracker = ApplicationTracker()

# Update application status
tracker.update_status(candidate_id=1, new_status="interview", notes="Passed initial screening")

# Get pipeline analytics
analytics = tracker.get_pipeline_analytics()
print(f"Total applications: {analytics['total_applications']}")
print(f"Conversion rate to hire: {analytics['conversion_rates']['hired']:.1f}%")
```

## Database Schema

The system uses SQLite with the following main tables:

- **job_postings**: Job posting information
- **candidates**: Candidate applications and profiles
- **interviews**: Interview scheduling and feedback
- **assessments**: Assessment questions, answers, and scores
- **status_log**: Audit trail of status changes

## API Integration

### Webhook Support
```python
# Example webhook for new applications
@app.route('/webhook/new_application', methods=['POST'])
def handle_new_application():
    data = request.json
    # Automatically trigger resume screening
    screener = ResumeScreener()
    result = screener.screen_resume(data['resume_path'], data['job_id'])
    return result
```

## Customization

### Custom Assessment Questions
Add your own question banks in `candidate_assessment.py`:

```python
self.question_banks['custom_domain'] = [
    "Your custom question 1",
    "Your custom question 2",
    # ... more questions
]
```

### Custom Scoring Algorithms
Modify scoring logic in the respective modules to match your hiring criteria.

### Custom Email Templates
Modify email templates in `interview_scheduler.py` for branded communications.

## Analytics & Reporting

The system provides comprehensive analytics including:

- Application volume trends
- Conversion rates by stage
- Average time to hire
- Interviewer performance
- Assessment score distributions
- Source effectiveness

## Security & Privacy

- All sensitive data is stored locally in SQLite
- Email credentials are handled securely
- Resume files are stored with proper access controls
- Audit trails for all actions
- GDPR-compliant data handling options

## Troubleshooting

### Common Issues

1. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **PDF extraction fails**
   - Ensure PyPDF2 is installed
   - Try alternative: `pip install pymupdf`

3. **Email not sending**
   - Check Gmail app password setup
   - Verify SMTP settings

4. **Calendar integration issues**
   - Verify Google Cloud project setup
   - Check API credentials

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is part of the Task Automation System.

## Support

For issues and questions:
- Check the troubleshooting section
- Review the demo script for examples
- Create an issue in the project repository

---

## Next Steps

After setting up the system:

1. **Configure your job postings** in the dashboard
2. **Upload sample resumes** to test screening
3. **Set up email/calendar integration** for full automation
4. **Customize assessment questions** for your roles
5. **Train your team** on the new workflow

The system is designed to scale with your hiring needs and can be customized for different industries and company sizes.
