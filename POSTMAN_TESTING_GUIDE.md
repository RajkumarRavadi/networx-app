# NETWORX API Testing with Postman

## 🚀 Setup Instructions

### 1. Server Setup
Ensure your Frappe server is running:
```bash
cd /home/frappeuser/frappe-bench
bench start
```

Server URL: `http://localhost:8000` or `http://mysite.local:8000`

### 2. Create Test Users
Create test users through Frappe console:
```python
# Student user
student = frappe.get_doc({
    "doctype": "User",
    "email": "student@test.com",
    "first_name": "Test",
    "last_name": "Student",
    "user_type": "Website User",
    "user_category": "Student",
    "enabled": 1
})
student.insert()
student.add_roles("LMS Student")
student.update_password("testpassword123")

# TPO user
tpo = frappe.get_doc({
    "doctype": "User",
    "email": "tpo@test.com",
    "first_name": "Test",
    "last_name": "TPO",
    "user_type": "Website User",
    "user_category": "TPO",
    "enabled": 1
})
tpo.insert()
tpo.add_roles("Course Creator")
tpo.update_password("testpassword123")
```

## 📋 Postman Collection Setup

### Environment Variables
Create a Postman environment with these variables:
- `base_url`: `http://localhost:8000`
- `api_key`: (will be set after login)
- `api_secret`: (will be set after login)

---

## 🔐 Authentication APIs

### 1. Login API Test

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.login`
- **Headers:**
  ```
  Content-Type: application/x-www-form-urlencoded
  ```
- **Body (x-www-form-urlencoded):**
  ```
  usr: student@test.com
  pwd: testpassword123
  ```

**Expected Response:**
```json
{
    "message": {
        "success": true,
        "message": "Login successful",
        "user": {
            "name": "student@test.com",
            "email": "student@test.com",
            "full_name": "Test Student",
            "user_image": null,
            "user_type": "Website User",
            "user_category": "Student",
            "phone_number": null,
            "mobile_no": null,
            "enabled": 1,
            "profile_completed": 0
        },
        "profile": null,
        "tokens": {
            "api_key": "abc123xyz789",
            "api_secret": "def456uvw012"
        },
        "roles": ["LMS Student"]
    }
}
```

**Post-Response Script (to save tokens):**
```javascript
if (pm.response.code === 200) {
    const response = pm.response.json();
    if (response.message && response.message.tokens) {
        pm.environment.set("api_key", response.message.tokens.api_key);
        pm.environment.set("api_secret", response.message.tokens.api_secret);
        console.log("Tokens saved successfully!");
    }
}
```

### 2. Register API Test

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.register`
- **Headers:**
  ```
  Content-Type: application/x-www-form-urlencoded
  ```
- **Body:**
  ```
  email: newstudent@test.com
  first_name: New
  last_name: Student
  user_category: Student
  phone_number: +1234567890
  ```

### 3. Logout API Test

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.logout`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  ```

---

## 📊 Dashboard APIs

### Get Dashboard Data

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_dashboard_data`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  ```

---

## 💼 Jobs APIs

### 1. Get Job Opportunities (Guest Access)

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_job_opportunities`
- **Params:**
  ```
  page: 1
  page_size: 10
  search: developer
  ```

### 2. Get Job Details

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_job_details`
- **Params:**
  ```
  job_id: JOB-001
  ```

### 3. Apply for Job (Authenticated)

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.apply_for_job`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  Content-Type: application/x-www-form-urlencoded
  ```
- **Body:**
  ```
  job_id: JOB-001
  cover_letter: I am interested in this position...
  ```

---

## 📚 Courses APIs

### 1. Get Courses (Guest Access)

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_courses`
- **Params:**
  ```
  page: 1
  page_size: 10
  search: python
  ```

### 2. Get Course Details

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_course_details`
- **Params:**
  ```
  course_id: COURSE-001
  ```

### 3. Enroll in Course (Authenticated)

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.enroll_in_course`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  Content-Type: application/x-www-form-urlencoded
  ```
- **Body:**
  ```
  course_id: COURSE-001
  ```

---

## 👤 Profile APIs

### 1. Get User Profile

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_user_profile`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  ```

### 2. Update User Profile

**Request:**
- **Method:** `POST`
- **URL:** `{{base_url}}/api/method/networx.networx.api.update_user_profile`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  Content-Type: application/json
  ```
- **Body (JSON):**
  ```json
  {
    "user_data": {
      "phone_number": "+1234567890",
      "bio": "Updated bio"
    },
    "profile_data": {
      "college_name": "ABC University",
      "branch": "Computer Science"
    }
  }
  ```

---

## 🔧 Utility APIs

### 1. Global Search

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.search`
- **Params:**
  ```
  query: python
  search_type: all
  limit: 10
  ```

### 2. Get Notifications (Authenticated)

**Request:**
- **Method:** `GET`
- **URL:** `{{base_url}}/api/method/networx.networx.api.get_notifications`
- **Headers:**
  ```
  Authorization: token {{api_key}}:{{api_secret}}
  ```
- **Params:**
  ```
  page: 1
  page_size: 20
  ```

---

## 🚨 Common Issues & Troubleshooting

### 1. CSRF Token Error
If you get CSRF token errors, add this header to all POST requests:
```
X-Frappe-CSRF-Token: {{csrf_token}}
```

### 2. Session Expired
If you get session expired errors, re-login to get new tokens.

### 3. Permission Denied
Ensure you're using the correct user category and roles for the API endpoint.

### 4. Server Not Running
Make sure your Frappe server is running:
```bash
bench start
```

---

## 📁 Sample Postman Collection

You can import this JSON collection into Postman:

```json
{
  "info": {
    "name": "NETWORX API Collection",
    "description": "Complete API collection for NETWORX mobile app"
  },
  "item": [
    {
      "name": "Authentication",
      "item": [
        {
          "name": "Login",
          "request": {
            "method": "POST",
            "header": [
              {
                "key": "Content-Type",
                "value": "application/x-www-form-urlencoded"
              }
            ],
            "body": {
              "mode": "urlencoded",
              "urlencoded": [
                {
                  "key": "usr",
                  "value": "student@test.com"
                },
                {
                  "key": "pwd",
                  "value": "testpassword123"
                }
              ]
            },
            "url": {
              "raw": "{{base_url}}/api/method/networx.networx.api.login",
              "host": ["{{base_url}}"],
              "path": ["api", "method", "networx.networx.api.login"]
            }
          }
        }
      ]
    }
  ]
}
```

---

## ✅ Testing Checklist

- [ ] Server is running on localhost:8000
- [ ] Test users are created
- [ ] Environment variables are set in Postman
- [ ] Login API returns success response
- [ ] Tokens are saved in environment variables
- [ ] Authenticated APIs work with saved tokens
- [ ] Guest APIs work without authentication
- [ ] Error responses are handled properly

Happy testing! 🎉



