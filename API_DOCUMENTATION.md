# NETWORX Mobile App API Documentation

## Overview
This document provides comprehensive documentation for the NETWORX mobile app APIs. The APIs are built on top of Frappe framework and provide endpoints for authentication, dashboard data, jobs, courses, and user management.

## Base URL
```
http://your-site-url:8000/api/method/networx.networx.api
```

## Authentication
Most APIs require authentication using API key and secret. After successful login, use the returned tokens in the Authorization header:

```
Authorization: token API_KEY:API_SECRET
```

---

## 🔐 Authentication APIs

### 1. Login
**Endpoint:** `POST /login`
**Guest Access:** ✅ Yes

**Parameters:**
- `usr` (string, required): Email address
- `pwd` (string, required): Password

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "user": {
    "name": "user@example.com",
    "email": "user@example.com",
    "full_name": "John Doe",
    "user_image": "/files/profile.jpg",
    "user_type": "Website User",
    "user_category": "Student",
    "phone_number": "+1234567890",
    "mobile_no": "+1234567890",
    "enabled": 1,
    "profile_completed": 0
  },
  "profile": {...},
  "tokens": {
    "api_key": "abc123",
    "api_secret": "xyz789"
  },
  "roles": ["LMS Student"]
}
```

### 2. Register
**Endpoint:** `POST /register`
**Guest Access:** ✅ Yes

**Parameters:**
- `email` (string, required): Email address
- `first_name` (string, required): First name
- `last_name` (string, required): Last name
- `user_category` (string, required): Student, TPO, Class Teacher, HR Manager
- `phone_number` (string, optional): Phone number

**Response:**
```json
{
  "success": true,
  "message": "Registration successful. Please complete your profile.",
  "user_id": "user@example.com"
}
```

### 3. Logout
**Endpoint:** `POST /logout`
**Authentication:** 🔒 Required

**Response:**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

### 4. Refresh Token
**Endpoint:** `POST /refresh_token`
**Authentication:** 🔒 Required

**Response:**
```json
{
  "success": true,
  "tokens": {
    "api_key": "new_api_key",
    "api_secret": "new_api_secret"
  }
}
```

---

## 📊 Dashboard APIs

### 1. Get Dashboard Data
**Endpoint:** `GET /get_dashboard_data`
**Authentication:** 🔒 Required

**Parameters:**
- `user_category` (string, optional): Override user category

**Response varies by user category:**

#### Student Dashboard:
```json
{
  "user_info": {
    "profile_completion": 75,
    "total_courses": 5,
    "completed_courses": 2,
    "in_progress_courses": 3
  },
  "courses": [...],
  "recent_jobs": [...],
  "upcoming_batches": [...],
  "quick_stats": {
    "total_enrollments": 5,
    "certificates_earned": 2,
    "assignments_submitted": 15,
    "quizzes_taken": 20
  }
}
```

#### TPO Dashboard:
```json
{
  "placement_stats": {
    "total_students": 150,
    "placed_students": 45,
    "active_job_postings": 12,
    "companies_partnered": 25
  },
  "recent_applications": [...],
  "popular_courses": [...]
}
```

---

## 💼 Jobs APIs

### 1. Get Job Opportunities
**Endpoint:** `GET /get_job_opportunities`
**Guest Access:** ✅ Yes

**Parameters:**
- `filters` (object, optional): Additional filters
- `search` (string, optional): Search query
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Items per page (default: 20)

**Response:**
```json
{
  "success": true,
  "jobs": [
    {
      "name": "job-001",
      "job_title": "Software Developer",
      "company_name": "Tech Corp",
      "company_logo": "/files/logo.jpg",
      "location": "New York",
      "country": "United States",
      "type": "Full-time",
      "description": "Job description...",
      "creation": "2024-01-01",
      "salary_range": "$60,000 - $80,000",
      "experience_required": "2-3 years",
      "applicants_count": 15,
      "posted_date": "01 Jan 2024"
    }
  ],
  "pagination": {
    "current_page": 1,
    "page_size": 20,
    "total_count": 50,
    "total_pages": 3,
    "has_next": true
  }
}
```

### 2. Get Job Details
**Endpoint:** `GET /get_job_details`
**Guest Access:** ✅ Yes

**Parameters:**
- `job_id` (string, required): Job ID

**Response:**
```json
{
  "success": true,
  "job": {
    "name": "job-001",
    "job_title": "Software Developer",
    "company_name": "Tech Corp",
    "description": "Full job description...",
    "requirements": "Job requirements...",
    "salary_range": "$60,000 - $80,000",
    "skills_required": "Python, JavaScript, React",
    "applicants_count": 15,
    "has_applied": false
  }
}
```

### 3. Apply for Job
**Endpoint:** `POST /apply_for_job`
**Authentication:** 🔒 Required

**Parameters:**
- `job_id` (string, required): Job ID
- `cover_letter` (string, optional): Cover letter
- `resume_file` (string, optional): Resume file path

**Response:**
```json
{
  "success": true,
  "message": "Application submitted successfully",
  "application_id": "app-001"
}
```

### 4. Get Job Categories
**Endpoint:** `GET /get_job_categories`
**Guest Access:** ✅ Yes

**Response:**
```json
{
  "success": true,
  "categories": ["Full-time", "Part-time", "Contract", "Internship"]
}
```

### 5. Get Job Locations
**Endpoint:** `GET /get_job_locations`
**Guest Access:** ✅ Yes

**Response:**
```json
{
  "success": true,
  "locations": [
    {"location": "New York", "country": "United States"},
    {"location": "London", "country": "United Kingdom"}
  ]
}
```

---

## 📚 Courses APIs

### 1. Get Courses
**Endpoint:** `GET /get_courses`
**Guest Access:** ✅ Yes

**Parameters:**
- `filters` (object, optional): Additional filters
- `search` (string, optional): Search query
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Items per page (default: 20)

**Response:**
```json
{
  "success": true,
  "courses": [
    {
      "name": "course-001",
      "title": "Python Programming",
      "short_introduction": "Learn Python basics",
      "image": "/files/course.jpg",
      "instructor": "instructor@example.com",
      "instructor_name": "John Smith",
      "instructor_image": "/files/instructor.jpg",
      "rating": 4.5,
      "enrollments": 150,
      "lessons_count": 25,
      "duration": "750 minutes",
      "is_enrolled": false,
      "paid_certificate": 1,
      "price_certificate": 50
    }
  ],
  "pagination": {...}
}
```

### 2. Get Course Details
**Endpoint:** `GET /get_course_details`
**Guest Access:** ✅ Yes

**Parameters:**
- `course_id` (string, required): Course ID

**Response:**
```json
{
  "success": true,
  "course": {
    "name": "course-001",
    "title": "Python Programming",
    "description": "Complete course description...",
    "chapters": [
      {
        "name": "chapter-001",
        "title": "Introduction",
        "lessons": [
          {
            "name": "lesson-001",
            "title": "Getting Started",
            "body": "Lesson content...",
            "youtube": "video_id",
            "quiz_id": "quiz-001"
          }
        ]
      }
    ],
    "instructor": {...},
    "enrollment_info": {
      "name": "enrollment-001",
      "progress": 45,
      "current_lesson": "lesson-005"
    },
    "reviews": [...]
  }
}
```

### 3. Enroll in Course
**Endpoint:** `POST /enroll_in_course`
**Authentication:** 🔒 Required

**Parameters:**
- `course_id` (string, required): Course ID

**Response:**
```json
{
  "success": true,
  "message": "Successfully enrolled in course",
  "enrollment_id": "enrollment-001"
}
```

### 4. Get Course Categories
**Endpoint:** `GET /get_course_categories`
**Guest Access:** ✅ Yes

**Response:**
```json
{
  "success": true,
  "categories": ["Programming", "Design", "Business", "Marketing"]
}
```

### 5. Get Featured Courses
**Endpoint:** `GET /get_featured_courses`
**Guest Access:** ✅ Yes

**Parameters:**
- `limit` (int, optional): Number of courses (default: 5)

**Response:**
```json
{
  "success": true,
  "courses": [...]
}
```

---

## 👤 User Profile APIs

### 1. Get User Profile
**Endpoint:** `GET /get_user_profile`
**Authentication:** 🔒 Required

**Response:**
```json
{
  "success": true,
  "user": {
    "name": "user@example.com",
    "email": "user@example.com",
    "full_name": "John Doe",
    "user_category": "Student",
    "profile_completed": 1
  },
  "profile": {
    "student_id": "STU001",
    "college_name": "ABC University",
    "branch": "Computer Science",
    "year_of_study": "3rd Year",
    "cgpa": 8.5
  },
  "roles": ["LMS Student"]
}
```

### 2. Update User Profile
**Endpoint:** `POST /update_user_profile`
**Authentication:** 🔒 Required

**Parameters:**
- `user_data` (object, optional): User fields to update
- `profile_data` (object, optional): Profile fields to update

**Response:**
```json
{
  "success": true,
  "message": "Profile updated successfully"
}
```

---

## 🔧 Utility APIs

### 1. Global Search
**Endpoint:** `GET /search`
**Guest Access:** ✅ Yes

**Parameters:**
- `query` (string, required): Search query
- `search_type` (string, optional): all, courses, jobs, users (default: all)
- `limit` (int, optional): Results limit (default: 10)

**Response:**
```json
{
  "success": true,
  "results": {
    "courses": [...],
    "jobs": [...],
    "users": [...]
  },
  "query": "python"
}
```

### 2. Get App Settings
**Endpoint:** `GET /get_app_settings`
**Guest Access:** ✅ Yes

**Response:**
```json
{
  "success": true,
  "settings": {
    "app_name": "NETWORX",
    "version": "1.0.0",
    "support_email": "support@networx.com",
    "features": {
      "courses": true,
      "jobs": true,
      "notifications": true
    }
  }
}
```

### 3. Get Notifications
**Endpoint:** `GET /get_notifications`
**Authentication:** 🔒 Required

**Parameters:**
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Items per page (default: 20)

**Response:**
```json
{
  "success": true,
  "notifications": [
    {
      "subject": "New course available",
      "email_content": "A new course has been published...",
      "read": 0,
      "creation": "2024-01-01 10:00:00"
    }
  ],
  "unread_count": 5,
  "pagination": {...}
}
```

### 4. Mark Notification Read
**Endpoint:** `POST /mark_notification_read`
**Authentication:** 🔒 Required

**Parameters:**
- `notification_id` (string, required): Notification ID

**Response:**
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

---

## Error Handling

All APIs return consistent error responses:

```json
{
  "success": false,
  "message": "Error description"
}
```

Common HTTP status codes:
- `200`: Success
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error

---

## Testing

Use the provided test script to test all APIs:

```bash
cd /home/frappeuser/frappe-bench/apps/networx/networx/networx
python test_api.py
```

Or use curl for individual API testing:

```bash
# Login
curl -X POST "http://localhost:8000/api/method/networx.networx.api.login" \
  -d "usr=test@example.com&pwd=password"

# Get jobs (guest access)
curl "http://localhost:8000/api/method/networx.networx.api.get_job_opportunities?page=1&page_size=10"

# Get dashboard (authenticated)
curl "http://localhost:8000/api/method/networx.networx.api.get_dashboard_data" \
  -H "Authorization: token API_KEY:API_SECRET"
```

---

## Mobile App Integration

### Authentication Flow
1. Call `/login` with credentials
2. Store returned tokens securely
3. Include tokens in subsequent API calls
4. Refresh tokens when needed

### Recommended Architecture
- Use token-based authentication
- Implement proper error handling
- Cache frequently accessed data
- Handle offline scenarios
- Implement proper logout flow

### Security Considerations
- Store tokens securely (keychain/keystore)
- Implement token refresh mechanism
- Use HTTPS in production
- Validate all user inputs
- Implement proper session management

---

## Migration and Deployment

To deploy these APIs:

1. **Install the app:**
```bash
bench --site your-site install-app networx
```

2. **Run migrations:**
```bash
bench --site your-site migrate
```

3. **Create sample data:**
```bash
bench --site your-site console
# Run scripts to create sample jobs and courses
```

4. **Test the APIs:**
```bash
python test_api.py
```

The APIs are now ready for mobile app integration!
