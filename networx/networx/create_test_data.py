"""
NETWORX Test Data Creation Script
Run this script to create test users and sample data for API testing
"""

import frappe
from frappe.utils import today, add_days

def create_test_users():
    """Create test users for different categories"""
    
    test_users = [
        {
            "email": "student@test.com",
            "first_name": "Test",
            "last_name": "Student",
            "user_category": "Student",
            "role": "LMS Student"
        },
        {
            "email": "tpo@test.com",
            "first_name": "Test",
            "last_name": "TPO",
            "user_category": "TPO",
            "role": "Course Creator"
        },
        {
            "email": "teacher@test.com",
            "first_name": "Test",
            "last_name": "Teacher",
            "user_category": "Class Teacher",
            "role": "Course Creator"
        },
        {
            "email": "hr@test.com",
            "first_name": "Test",
            "last_name": "HR",
            "user_category": "HR Manager",
            "role": "System Manager"
        }
    ]
    
    for user_data in test_users:
        if not frappe.db.exists("User", user_data["email"]):
            try:
                user = frappe.get_doc({
                    "doctype": "User",
                    "email": user_data["email"],
                    "first_name": user_data["first_name"],
                    "last_name": user_data["last_name"],
                    "user_type": "Website User",
                    "user_category": user_data["user_category"],
                    "enabled": 1,
                    "send_welcome_email": 0
                })
                user.insert(ignore_permissions=True)
                user.add_roles(user_data["role"])
                user.update_password("testpassword123")
                
                print(f"✅ Created user: {user_data['email']}")
                
            except Exception as e:
                print(f"❌ Error creating user {user_data['email']}: {str(e)}")
        else:
            print(f"ℹ️  User already exists: {user_data['email']}")

def create_sample_jobs():
    """Create sample job opportunities"""
    
    sample_jobs = [
        {
            "job_title": "Python Developer",
            "company_name": "Tech Solutions Inc",
            "location": "New York",
            "country": "United States",
            "type": "Full-time",
            "status": "Open",
            "description": "<p>We are looking for a skilled Python developer to join our team. The candidate should have experience with Django, Flask, and REST APIs.</p>",
            "requirements": "<p>- 2+ years Python experience<br>- Knowledge of Django/Flask<br>- Experience with REST APIs<br>- Git version control</p>",
            "salary_range": "$60,000 - $80,000",
            "experience_required": "2-3 years",
            "skills_required": "Python, Django, Flask, REST APIs, Git",
            "application_deadline": add_days(today(), 30),
            "contact_email": "hr@techsolutions.com"
        },
        {
            "job_title": "Frontend Developer",
            "company_name": "Digital Innovations",
            "location": "San Francisco",
            "country": "United States",
            "type": "Full-time",
            "status": "Open",
            "description": "<p>Join our frontend team to build amazing user interfaces using React and modern JavaScript.</p>",
            "requirements": "<p>- 3+ years frontend experience<br>- Expert in React.js<br>- Knowledge of TypeScript<br>- Experience with state management</p>",
            "salary_range": "$70,000 - $90,000",
            "experience_required": "3-4 years",
            "skills_required": "React, JavaScript, TypeScript, CSS, HTML",
            "application_deadline": add_days(today(), 45),
            "contact_email": "careers@digitalinnovations.com"
        },
        {
            "job_title": "Data Science Intern",
            "company_name": "Analytics Pro",
            "location": "Boston",
            "country": "United States",
            "type": "Internship",
            "status": "Open",
            "description": "<p>Great opportunity for students to learn data science in a real-world environment.</p>",
            "requirements": "<p>- Current student in related field<br>- Knowledge of Python/R<br>- Basic statistics knowledge<br>- Eager to learn</p>",
            "salary_range": "$15 - $20 per hour",
            "experience_required": "0-1 years",
            "skills_required": "Python, R, Statistics, Machine Learning basics",
            "application_deadline": add_days(today(), 20),
            "contact_email": "internships@analyticspro.com"
        }
    ]
    
    for job_data in sample_jobs:
        try:
            if not frappe.db.exists("Job Opportunity", {"job_title": job_data["job_title"], "company_name": job_data["company_name"]}):
                job = frappe.get_doc({
                    "doctype": "Job Opportunity",
                    **job_data
                })
                job.insert(ignore_permissions=True)
                print(f"✅ Created job: {job_data['job_title']} at {job_data['company_name']}")
            else:
                print(f"ℹ️  Job already exists: {job_data['job_title']} at {job_data['company_name']}")
                
        except Exception as e:
            print(f"❌ Error creating job {job_data['job_title']}: {str(e)}")

def create_student_profiles():
    """Create student profiles for test users"""
    
    student_email = "student@test.com"
    if frappe.db.exists("User", student_email):
        if not frappe.db.exists("Student Profile", {"user": student_email}):
            try:
                profile = frappe.get_doc({
                    "doctype": "Student Profile",
                    "user": student_email,
                    "student_id": "STU001",
                    "college_name": "ABC University",
                    "branch": "Computer Science",
                    "year_of_study": "3rd Year",
                    "graduation_year": 2025,
                    "cgpa": 8.5,
                    "current_semester": 6,
                    "alternate_phone": "+1234567890",
                    "permanent_address": "123 Main St, City, State",
                    "current_address": "456 College Ave, University City"
                })
                profile.insert(ignore_permissions=True)
                print("✅ Created student profile")
            except Exception as e:
                print(f"❌ Error creating student profile: {str(e)}")
        else:
            print("ℹ️  Student profile already exists")

def run_all():
    """Run all test data creation functions"""
    print("🚀 Creating test data for NETWORX APIs...")
    print("=" * 50)
    
    print("\n1. Creating test users...")
    create_test_users()
    
    print("\n2. Creating sample jobs...")
    create_sample_jobs()
    
    print("\n3. Creating student profiles...")
    create_student_profiles()
    
    print("\n✅ Test data creation completed!")
    print("\n📋 Test Credentials:")
    print("Student: student@test.com / testpassword123")
    print("TPO: tpo@test.com / testpassword123")
    print("Teacher: teacher@test.com / testpassword123")
    print("HR: hr@test.com / testpassword123")
    
    print("\n🔗 API Base URL: http://localhost:8000/api/method/networx.networx.api")

if __name__ == "__main__":
    run_all()



