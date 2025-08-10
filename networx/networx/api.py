"""
NETWORX Mobile App API Endpoints
Comprehensive API collection for authentication, dashboard, jobs, courses, and user management.
"""

import frappe
import json
from frappe import _
from frappe.utils import now, cint, flt, today, getdate, add_days, format_date
from frappe.auth import LoginManager
from frappe.sessions import Session
from frappe.utils.password import check_password
from datetime import datetime, timedelta

# ===============================
# AUTHENTICATION APIs
# ===============================

@frappe.whitelist(allow_guest=True)
def login(usr, pwd):
    """
    Mobile app login API
    Returns user details and authentication token
    """
    try:
        # Validate credentials
        login_manager = LoginManager()
        login_manager.authenticate(usr, pwd)
        login_manager.post_login()
        
        # Get user details
        user = frappe.get_doc("User", frappe.session.user)
        
        # Get user profile based on category
        profile = None
        if user.user_category:
            profile_doctypes = {
                "Student": "Student Profile",
                "TPO": "TPO Profile",
                "Class Teacher": "Class Teacher Profile",
                "HR Manager": "HR Manager Profile"
            }
            
            doctype = profile_doctypes.get(user.user_category)
            if doctype and frappe.db.exists(doctype, {"user": user.name}):
                profile = frappe.get_doc(doctype, {"user": user.name})
        
        # Generate API key and secret for mobile app
        api_key = user.api_key or frappe.generate_hash(length=15)
        api_secret = user.api_secret or frappe.generate_hash(length=15)
        
        if not user.api_key:
            user.api_key = api_key
        if not user.api_secret:
            user.api_secret = api_secret
        user.save(ignore_permissions=True)
        
        return {
            "success": True,
            "message": "Login successful",
            "user": {
                "name": user.name,
                "email": user.email,
                "full_name": user.full_name,
                "user_image": user.user_image,
                "user_type": user.user_type,
                "user_category": user.user_category,
                "phone_number": user.phone_number,
                "mobile_no": user.mobile_no,
                "enabled": user.enabled,
                "profile_completed": user.networx_profile_completed
            },
            "profile": profile.as_dict() if profile else None,
            "tokens": {
                "api_key": api_key,
                "api_secret": api_secret
            },
            "roles": frappe.get_roles(user.name)
        }
        
    except frappe.exceptions.AuthenticationError:
        return {
            "success": False,
            "message": "Invalid credentials"
        }
    except Exception as e:
        frappe.log_error(f"Login API Error: {str(e)}")
        return {
            "success": False,
            "message": "Login failed. Please try again."
        }

@frappe.whitelist(allow_guest=True)
def register(email, first_name, last_name, user_category, phone_number=None):
    """
    Mobile app registration API
    """
    try:
        # Check if user already exists
        if frappe.db.exists("User", email):
            return {
                "success": False,
                "message": "User already exists with this email"
            }
        
        # Create new user
        user = frappe.get_doc({
            "doctype": "User",
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "user_type": "Website User",
            "user_category": user_category,
            "phone_number": phone_number,
            "enabled": 1,
            "send_welcome_email": 0
        })
        user.insert(ignore_permissions=True)
        
        # Add default role based on category
        role_mapping = {
            "Student": "LMS Student",
            "TPO": "Course Creator",
            "Class Teacher": "Course Creator",
            "HR Manager": "System Manager"
        }
        
        default_role = role_mapping.get(user_category, "LMS Student")
        user.add_roles(default_role)
        
        return {
            "success": True,
            "message": "Registration successful. Please complete your profile.",
            "user_id": user.name
        }
        
    except Exception as e:
        frappe.log_error(f"Registration API Error: {str(e)}")
        return {
            "success": False,
            "message": "Registration failed. Please try again."
        }

@frappe.whitelist()
def logout():
    """
    Mobile app logout API
    """
    frappe.local.login_manager.logout()
    return {"success": True, "message": "Logged out successfully"}

@frappe.whitelist()
def refresh_token():
    """
    Refresh authentication token
    """
    try:
        user = frappe.get_doc("User", frappe.session.user)
        # Generate new tokens
        api_key = frappe.generate_hash(length=15)
        api_secret = frappe.generate_hash(length=15)
        
        user.api_key = api_key
        user.api_secret = api_secret
        user.save(ignore_permissions=True)
        
        return {
            "success": True,
            "tokens": {
                "api_key": api_key,
                "api_secret": api_secret
            }
        }
    except Exception as e:
        frappe.log_error(f"Token Refresh Error: {str(e)}")
        return {"success": False, "message": "Token refresh failed"}

# ===============================
# DASHBOARD APIs
# ===============================

@frappe.whitelist()
def get_dashboard_data(user_category=None):
    """
    Get dashboard data based on user category
    """
    user = frappe.session.user
    user_doc = frappe.get_doc("User", user)
    category = user_category or user_doc.user_category
    
    if category == "Student":
        return get_student_dashboard()
    elif category == "TPO":
        return get_tpo_dashboard()
    elif category == "Class Teacher":
        return get_teacher_dashboard()
    elif category == "HR Manager":
        return get_hr_dashboard()
    else:
        return get_general_dashboard()

def get_student_dashboard():
    """Dashboard data for students"""
    user = frappe.session.user
    
    # Get student profile
    student_profile = None
    if frappe.db.exists("Student Profile", {"user": user}):
        student_profile = frappe.get_doc("Student Profile", {"user": user})
    
    # Get enrolled courses
    enrollments = frappe.get_all(
        "LMS Enrollment",
        filters={"member": user},
        fields=["course", "progress", "current_lesson", "member_type"]
    )
    
    courses = []
    for enrollment in enrollments:
        course = frappe.get_doc("LMS Course", enrollment.course)
        courses.append({
            "name": course.name,
            "title": course.title,
            "description": course.short_introduction,
            "image": course.image,
            "progress": enrollment.progress,
            "current_lesson": enrollment.current_lesson,
            "instructor": course.instructor,
            "rating": course.rating,
            "lessons_count": len(course.get_lessons())
        })
    
    # Get recent jobs
    recent_jobs = get_recent_jobs(limit=5)
    
    # Get upcoming batches
    upcoming_batches = frappe.get_all(
        "LMS Batch",
        filters={
            "start_date": [">=", today()],
            "published": 1
        },
        fields=["name", "title", "start_date", "end_date", "seat_count"],
        order_by="start_date asc",
        limit=3
    )
    
    return {
        "user_info": {
            "profile_completion": student_profile.profile_completion_percentage if student_profile else 0,
            "total_courses": len(courses),
            "completed_courses": len([c for c in courses if c["progress"] == 100]),
            "in_progress_courses": len([c for c in courses if 0 < c["progress"] < 100])
        },
        "courses": courses[:5],  # Latest 5 courses
        "recent_jobs": recent_jobs,
        "upcoming_batches": upcoming_batches,
        "quick_stats": {
            "total_enrollments": len(enrollments),
            "certificates_earned": frappe.db.count("LMS Certificate", {"member": user}),
            "assignments_submitted": frappe.db.count("LMS Assignment Submission", {"member": user}),
            "quizzes_taken": frappe.db.count("LMS Quiz Submission", {"member": user})
        }
    }

def get_tpo_dashboard():
    """Dashboard data for TPO"""
    # Get placement statistics
    placement_stats = {
        "total_students": frappe.db.count("Student Profile"),
        "placed_students": 0,  # This would need custom logic based on your placement tracking
        "active_job_postings": frappe.db.count("Job Opportunity", {"status": "Open"}),
        "companies_partnered": 0  # Custom logic needed
    }
    
    # Get recent job applications
    recent_applications = frappe.get_all(
        "Job Application",
        fields=["name", "job_title", "applicant_name", "status", "creation"],
        order_by="creation desc",
        limit=10
    )
    
    # Get course completion rates
    course_stats = frappe.get_all(
        "LMS Course",
        fields=["name", "title", "enrollments"],
        filters={"published": 1},
        order_by="enrollments desc",
        limit=5
    )
    
    return {
        "placement_stats": placement_stats,
        "recent_applications": recent_applications,
        "popular_courses": course_stats,
        "upcoming_events": []  # Add event tracking if needed
    }

def get_teacher_dashboard():
    """Dashboard data for Class Teacher"""
    user = frappe.session.user
    
    # Get courses taught by teacher
    taught_courses = frappe.get_all(
        "LMS Course",
        filters={"instructor": user},
        fields=["name", "title", "enrollments", "rating", "published"]
    )
    
    # Get recent student submissions
    recent_submissions = frappe.get_all(
        "LMS Assignment Submission",
        fields=["name", "assignment", "member_name", "status", "creation"],
        order_by="creation desc",
        limit=10
    )
    
    return {
        "taught_courses": taught_courses,
        "course_stats": {
            "total_courses": len(taught_courses),
            "total_students": sum([course.enrollments for course in taught_courses]),
            "avg_rating": sum([course.rating or 0 for course in taught_courses]) / len(taught_courses) if taught_courses else 0
        },
        "recent_submissions": recent_submissions,
        "pending_evaluations": frappe.db.count("LMS Assignment Submission", {"status": "Submitted"})
    }

def get_hr_dashboard():
    """Dashboard data for HR Manager"""
    # HR specific dashboard data
    hr_stats = {
        "total_employees": frappe.db.count("User", {"user_type": "System User", "enabled": 1}),
        "total_students": frappe.db.count("User", {"user_category": "Student"}),
        "active_courses": frappe.db.count("LMS Course", {"published": 1}),
        "job_applications": frappe.db.count("Job Application")
    }
    
    return {
        "hr_stats": hr_stats,
        "system_overview": {
            "total_users": frappe.db.count("User", {"enabled": 1}),
            "course_completions": frappe.db.count("LMS Enrollment", {"progress": ["like", "%100%"]}),
            "certificates_issued": frappe.db.count("LMS Certificate", {"published": 1})
        }
    }

def get_general_dashboard():
    """General dashboard for other user types"""
    return {
        "message": "Welcome to NETWORX",
        "available_courses": frappe.db.count("LMS Course", {"published": 1}),
        "total_users": frappe.db.count("User", {"enabled": 1}),
        "job_opportunities": frappe.db.count("Job Opportunity")
    }

# ===============================
# JOBS APIs
# ===============================

@frappe.whitelist(allow_guest=True)
def get_job_opportunities(filters=None, search=None, page=1, page_size=20):
    """
    Get job opportunities with pagination and filters
    """
    try:
        # Base filters
        base_filters = {}
        
        # Apply additional filters
        if filters:
            if isinstance(filters, str):
                filters = json.loads(filters)
            base_filters.update(filters)
        
        # Search functionality
        or_filters = {}
        if search:
            or_filters = {
                "job_title": ["like", f"%{search}%"],
                "company_name": ["like", f"%{search}%"],
                "location": ["like", f"%{search}%"]
            }
        
        # Calculate offset
        start = (page - 1) * page_size
        
        # Get jobs
        jobs = frappe.get_all(
            "Job Opportunity",
            filters=base_filters,
            or_filters=or_filters if or_filters else None,
            fields=[
                "name", "job_title", "company_name", "company_logo", 
                "location", "country", "type", "description", 
                "creation", "salary_range", "experience_required"
            ],
            order_by="creation desc",
            start=start,
            page_length=page_size
        )
        
        # Add applicant count for each job
        for job in jobs:
            job.description = frappe.utils.strip_html_tags(job.description)[:200] + "..."
            job.applicants_count = frappe.db.count("Job Application", {"job": job.name})
            job.posted_date = format_date(job.creation, "dd MMM yyyy")
        
        # Get total count for pagination
        total_count = frappe.db.count("Job Opportunity", filters=base_filters)
        
        return {
            "success": True,
            "jobs": jobs,
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": (total_count + page_size - 1) // page_size,
                "has_next": start + page_size < total_count
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Get Jobs API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch jobs"}

@frappe.whitelist(allow_guest=True)
def get_job_details(job_id):
    """
    Get detailed information about a specific job
    """
    try:
        job = frappe.get_doc("Job Opportunity", job_id)
        
        # Get applicants count
        applicants_count = frappe.db.count("Job Application", {"job": job_id})
        
        # Check if current user has applied
        has_applied = False
        if frappe.session.user != "Guest":
            has_applied = frappe.db.exists("Job Application", {
                "job": job_id,
                "applicant": frappe.session.user
            })
        
        return {
            "success": True,
            "job": {
                "name": job.name,
                "job_title": job.job_title,
                "company_name": job.company_name,
                "company_logo": job.company_logo,
                "company_website": job.company_website,
                "location": job.location,
                "country": job.country,
                "type": job.type,
                "description": job.description,
                "requirements": job.requirements if hasattr(job, 'requirements') else "",
                "salary_range": job.salary_range if hasattr(job, 'salary_range') else "",
                "experience_required": job.experience_required if hasattr(job, 'experience_required') else "",
                "skills_required": job.skills_required if hasattr(job, 'skills_required') else "",
                "posted_date": format_date(job.creation, "dd MMM yyyy"),
                "applicants_count": applicants_count,
                "has_applied": has_applied
            }
        }
        
    except frappe.DoesNotExistError:
        return {"success": False, "message": "Job not found"}
    except Exception as e:
        frappe.log_error(f"Get Job Details API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch job details"}

@frappe.whitelist()
def apply_for_job(job_id, cover_letter=None, resume_file=None):
    """
    Apply for a job opportunity
    """
    try:
        user = frappe.session.user
        
        # Check if user has already applied
        if frappe.db.exists("Job Application", {"job": job_id, "applicant": user}):
            return {"success": False, "message": "You have already applied for this job"}
        
        # Get user details
        user_doc = frappe.get_doc("User", user)
        
        # Create job application
        application = frappe.get_doc({
            "doctype": "Job Application",
            "job": job_id,
            "applicant": user,
            "applicant_name": user_doc.full_name,
            "applicant_email": user_doc.email,
            "cover_letter": cover_letter,
            "resume": resume_file,
            "application_date": today(),
            "status": "Applied"
        })
        application.insert()
        
        return {
            "success": True,
            "message": "Application submitted successfully",
            "application_id": application.name
        }
        
    except Exception as e:
        frappe.log_error(f"Job Application API Error: {str(e)}")
        return {"success": False, "message": "Failed to submit application"}

def get_recent_jobs(limit=10):
    """Helper function to get recent jobs"""
    return frappe.get_all(
        "Job Opportunity",
        fields=[
            "name", "job_title", "company_name", "location", 
            "type", "creation", "company_logo"
        ],
        order_by="creation desc",
        limit=limit
    )

@frappe.whitelist(allow_guest=True)
def get_job_categories():
    """Get available job categories/types"""
    categories = frappe.get_all(
        "Job Opportunity",
        fields=["type"],
        group_by="type"
    )
    
    return {
        "success": True,
        "categories": [cat.type for cat in categories if cat.type]
    }

@frappe.whitelist(allow_guest=True)
def get_job_locations():
    """Get available job locations"""
    locations = frappe.get_all(
        "Job Opportunity",
        fields=["location", "country"],
        group_by="location"
    )
    
    return {
        "success": True,
        "locations": [{"location": loc.location, "country": loc.country} for loc in locations if loc.location]
    }

# ===============================
# COURSES APIs
# ===============================

@frappe.whitelist(allow_guest=True)
def get_courses(filters=None, search=None, page=1, page_size=20):
    """
    Get courses with pagination and filters
    """
    try:
        # Base filters
        base_filters = {"published": 1}
        
        # Apply additional filters
        if filters:
            if isinstance(filters, str):
                filters = json.loads(filters)
            base_filters.update(filters)
        
        # Search functionality
        or_filters = {}
        if search:
            or_filters = {
                "title": ["like", f"%{search}%"],
                "short_introduction": ["like", f"%{search}%"],
                "instructor": ["like", f"%{search}%"]
            }
        
        # Calculate offset
        start = (page - 1) * page_size
        
        # Get courses
        courses = frappe.get_all(
            "LMS Course",
            filters=base_filters,
            or_filters=or_filters if or_filters else None,
            fields=[
                "name", "title", "short_introduction", "image", 
                "instructor", "rating", "enrollments", "course_intro",
                "paid_certificate", "price_certificate", "creation",
                "upcoming", "start_date", "end_date"
            ],
            order_by="creation desc",
            start=start,
            page_length=page_size
        )
        
        # Add additional information for each course
        for course in courses:
            # Get instructor details
            if course.instructor:
                instructor_details = frappe.get_value(
                    "User", course.instructor, 
                    ["full_name", "user_image"], as_dict=True
                )
                course.instructor_name = instructor_details.full_name if instructor_details else course.instructor
                course.instructor_image = instructor_details.user_image if instructor_details else None
            
            # Get lesson count
            course.lessons_count = frappe.db.count("Course Lesson", {"course": course.name})
            
            # Get duration (if available)
            course.duration = get_course_duration(course.name)
            
            # Check if user is enrolled
            course.is_enrolled = False
            if frappe.session.user != "Guest":
                course.is_enrolled = frappe.db.exists("LMS Enrollment", {
                    "course": course.name,
                    "member": frappe.session.user
                })
        
        # Get total count for pagination
        total_count = frappe.db.count("LMS Course", filters=base_filters)
        
        return {
            "success": True,
            "courses": courses,
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": (total_count + page_size - 1) // page_size,
                "has_next": start + page_size < total_count
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Get Courses API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch courses"}

@frappe.whitelist(allow_guest=True)
def get_course_details(course_id):
    """
    Get detailed information about a specific course
    """
    try:
        course = frappe.get_doc("LMS Course", course_id)
        
        # Get chapters and lessons
        chapters = []
        for chapter_ref in course.get("chapters", []):
            chapter = frappe.get_doc("Course Chapter", chapter_ref.chapter)
            lessons = []
            
            for lesson_ref in chapter.get("lessons", []):
                lesson = frappe.get_doc("Course Lesson", lesson_ref.lesson)
                lessons.append({
                    "name": lesson.name,
                    "title": lesson.title,
                    "body": lesson.body[:200] + "..." if lesson.body else "",
                    "youtube": lesson.youtube,
                    "quiz_id": lesson.quiz_id,
                    "assignment": lesson.assignment
                })
            
            chapters.append({
                "name": chapter.name,
                "title": chapter.title,
                "lessons": lessons
            })
        
        # Get instructor details
        instructor_details = None
        if course.instructor:
            instructor_details = frappe.get_value(
                "User", course.instructor,
                ["full_name", "user_image", "bio"], as_dict=True
            )
        
        # Check enrollment status
        enrollment_info = None
        if frappe.session.user != "Guest":
            enrollment = frappe.db.get_value(
                "LMS Enrollment",
                {"course": course_id, "member": frappe.session.user},
                ["name", "progress", "current_lesson"], as_dict=True
            )
            enrollment_info = enrollment
        
        # Get reviews
        reviews = frappe.get_all(
            "LMS Course Review",
            filters={"course": course_id},
            fields=["rating", "review", "reviewer", "creation"],
            order_by="creation desc",
            limit=5
        )
        
        return {
            "success": True,
            "course": {
                "name": course.name,
                "title": course.title,
                "short_introduction": course.short_introduction,
                "description": course.description,
                "image": course.image,
                "course_intro": course.course_intro,
                "instructor": instructor_details,
                "rating": course.rating,
                "enrollments": course.enrollments,
                "lessons_count": len([lesson for chapter in chapters for lesson in chapter["lessons"]]),
                "chapters_count": len(chapters),
                "chapters": chapters,
                "paid_certificate": course.paid_certificate,
                "price_certificate": course.price_certificate,
                "upcoming": course.upcoming,
                "start_date": course.start_date,
                "end_date": course.end_date,
                "enrollment_info": enrollment_info,
                "reviews": reviews,
                "tags": course.tags if hasattr(course, 'tags') else []
            }
        }
        
    except frappe.DoesNotExistError:
        return {"success": False, "message": "Course not found"}
    except Exception as e:
        frappe.log_error(f"Get Course Details API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch course details"}

@frappe.whitelist()
def enroll_in_course(course_id):
    """
    Enroll user in a course
    """
    try:
        user = frappe.session.user
        
        # Check if already enrolled
        if frappe.db.exists("LMS Enrollment", {"course": course_id, "member": user}):
            return {"success": False, "message": "Already enrolled in this course"}
        
        # Get user details
        user_doc = frappe.get_doc("User", user)
        
        # Create enrollment
        enrollment = frappe.get_doc({
            "doctype": "LMS Enrollment",
            "course": course_id,
            "member": user,
            "member_name": user_doc.full_name,
            "member_type": "Student",
            "progress": 0
        })
        enrollment.insert()
        
        return {
            "success": True,
            "message": "Successfully enrolled in course",
            "enrollment_id": enrollment.name
        }
        
    except Exception as e:
        frappe.log_error(f"Course Enrollment API Error: {str(e)}")
        return {"success": False, "message": "Failed to enroll in course"}

def get_course_duration(course_name):
    """Helper function to calculate course duration"""
    # This is a placeholder - implement based on your course structure
    lesson_count = frappe.db.count("Course Lesson", {"course": course_name})
    return f"{lesson_count * 30} minutes"  # Assuming 30 min per lesson

@frappe.whitelist(allow_guest=True)
def get_course_categories():
    """Get available course categories"""
    categories = frappe.get_all(
        "LMS Course",
        fields=["category"],
        filters={"published": 1},
        group_by="category"
    )
    
    return {
        "success": True,
        "categories": [cat.category for cat in categories if cat.category]
    }

@frappe.whitelist(allow_guest=True)
def get_featured_courses(limit=5):
    """Get featured/popular courses"""
    courses = frappe.get_all(
        "LMS Course",
        filters={"published": 1},
        fields=[
            "name", "title", "short_introduction", "image", 
            "instructor", "rating", "enrollments"
        ],
        order_by="enrollments desc, rating desc",
        limit=limit
    )
    
    return {
        "success": True,
        "courses": courses
    }

# ===============================
# USER PROFILE APIs
# ===============================

@frappe.whitelist()
def get_user_profile():
    """Get current user's complete profile"""
    try:
        user = frappe.session.user
        user_doc = frappe.get_doc("User", user)
        
        # Get role-specific profile
        profile = None
        if user_doc.user_category:
            profile_doctypes = {
                "Student": "Student Profile",
                "TPO": "TPO Profile",
                "Class Teacher": "Class Teacher Profile",
                "HR Manager": "HR Manager Profile"
            }
            
            doctype = profile_doctypes.get(user_doc.user_category)
            if doctype and frappe.db.exists(doctype, {"user": user}):
                profile = frappe.get_doc(doctype, {"user": user})
        
        return {
            "success": True,
            "user": {
                "name": user_doc.name,
                "email": user_doc.email,
                "full_name": user_doc.full_name,
                "first_name": user_doc.first_name,
                "last_name": user_doc.last_name,
                "user_image": user_doc.user_image,
                "user_type": user_doc.user_type,
                "user_category": user_doc.user_category,
                "phone_number": user_doc.phone_number,
                "mobile_no": user_doc.mobile_no,
                "bio": user_doc.bio,
                "location": user_doc.location,
                "profile_completed": user_doc.networx_profile_completed
            },
            "profile": profile.as_dict() if profile else None,
            "roles": frappe.get_roles(user)
        }
        
    except Exception as e:
        frappe.log_error(f"Get User Profile API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch user profile"}

@frappe.whitelist()
def update_user_profile(user_data=None, profile_data=None):
    """Update user profile"""
    try:
        user = frappe.session.user
        
        # Update user document
        if user_data:
            user_doc = frappe.get_doc("User", user)
            for field, value in user_data.items():
                if hasattr(user_doc, field) and field not in ['name', 'email']:  # Protect critical fields
                    user_doc.set(field, value)
            user_doc.save()
        
        # Update profile document
        if profile_data:
            user_doc = frappe.get_doc("User", user)
            if user_doc.user_category:
                profile_doctypes = {
                    "Student": "Student Profile",
                    "TPO": "TPO Profile",
                    "Class Teacher": "Class Teacher Profile",
                    "HR Manager": "HR Manager Profile"
                }
                
                doctype = profile_doctypes.get(user_doc.user_category)
                if doctype and frappe.db.exists(doctype, {"user": user}):
                    profile = frappe.get_doc(doctype, {"user": user})
                    for field, value in profile_data.items():
                        if hasattr(profile, field):
                            profile.set(field, value)
                    profile.save()
        
        return {
            "success": True,
            "message": "Profile updated successfully"
        }
        
    except Exception as e:
        frappe.log_error(f"Update User Profile API Error: {str(e)}")
        return {"success": False, "message": "Failed to update profile"}

# ===============================
# UTILITY APIs
# ===============================

@frappe.whitelist(allow_guest=True)
def search(query, search_type="all", limit=10):
    """
    Global search API
    """
    results = {
        "courses": [],
        "jobs": [],
        "users": []
    }
    
    if search_type in ["all", "courses"]:
        courses = frappe.get_all(
            "LMS Course",
            filters={
                "published": 1,
                "title": ["like", f"%{query}%"]
            },
            fields=["name", "title", "short_introduction", "image"],
            limit=limit
        )
        results["courses"] = courses
    
    if search_type in ["all", "jobs"]:
        jobs = frappe.get_all(
            "Job Opportunity",
            or_filters={
                "job_title": ["like", f"%{query}%"],
                "company_name": ["like", f"%{query}%"]
            },
            fields=["name", "job_title", "company_name", "location"],
            limit=limit
        )
        results["jobs"] = jobs
    
    if search_type in ["all", "users"] and frappe.session.user != "Guest":
        users = frappe.get_all(
            "User",
            filters={
                "enabled": 1,
                "full_name": ["like", f"%{query}%"]
            },
            fields=["name", "full_name", "user_image"],
            limit=limit
        )
        results["users"] = users
    
    return {
        "success": True,
        "results": results,
        "query": query
    }

@frappe.whitelist(allow_guest=True)
def get_app_settings():
    """Get app configuration and settings"""
    return {
        "success": True,
        "settings": {
            "app_name": "NETWORX",
            "version": "1.0.0",
            "support_email": "support@networx.com",
            "terms_url": "/terms",
            "privacy_url": "/privacy",
            "features": {
                "courses": True,
                "jobs": True,
                "notifications": True,
                "certificates": True
            }
        }
    }

@frappe.whitelist()
def get_notifications(page=1, page_size=20):
    """Get user notifications"""
    try:
        user = frappe.session.user
        start = (page - 1) * page_size
        
        notifications = frappe.get_all(
            "Notification Log",
            filters={"for_user": user},
            fields=["subject", "email_content", "read", "creation", "name"],
            order_by="creation desc",
            start=start,
            page_length=page_size
        )
        
        total_count = frappe.db.count("Notification Log", {"for_user": user})
        unread_count = frappe.db.count("Notification Log", {"for_user": user, "read": 0})
        
        return {
            "success": True,
            "notifications": notifications,
            "unread_count": unread_count,
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": (total_count + page_size - 1) // page_size
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Get Notifications API Error: {str(e)}")
        return {"success": False, "message": "Failed to fetch notifications"}

@frappe.whitelist()
def mark_notification_read(notification_id):
    """Mark notification as read"""
    try:
        frappe.db.set_value("Notification Log", notification_id, "read", 1)
        return {"success": True, "message": "Notification marked as read"}
    except Exception as e:
        frappe.log_error(f"Mark Notification Read API Error: {str(e)}")
        return {"success": False, "message": "Failed to mark notification as read"}
