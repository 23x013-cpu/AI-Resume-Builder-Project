from flask import Flask, render_template, request, jsonify, send_from_directory
from database import get_db_connection, save_resume_data, save_user_registration, save_job_application
from resume_parser import parse_resume, extract_skills, extract_degree
from job_matcher import recommend_jobs, get_job_recommendations_with_details, calculate_match_score
import os
import json
from datetime import datetime
import traceback

app = Flask(__name__, 
            static_folder='.',  # Serve static files from current directory
            static_url_path='')  # Empty URL path for static files

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ============================================
# Helper Functions
# ============================================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_type(filename):
    """Get file type from extension"""
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else None

# ============================================
# Serve HTML Pages
# ============================================

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/index.html')
def index_html():
    return send_from_directory('.', 'index.html')

@app.route('/resume-builder.html')
def resume_builder():
    return send_from_directory('.', 'resume-builder.html')

@app.route('/upload-resume.html')
def upload_resume():
    return send_from_directory('.', 'upload-resume.html')

@app.route('/jobs.html')
def jobs():
    return send_from_directory('.', 'jobs.html')

@app.route('/dashboard.html')
def dashboard():
    return send_from_directory('.', 'dashboard.html')

@app.route('/login.html')
def login():
    return send_from_directory('.', 'login.html')

# ============================================
# API Endpoints
# ============================================

@app.route('/api/save-resume', methods=['POST'])
def save_resume():
    """
    API endpoint to save resume data from resume builder
    """
    try:
        data = request.json
        user_id = data.get('user_id')
        resume_data = data.get('resume_data')
        
        if not user_id or not resume_data:
            return jsonify({
                'success': False,
                'message': 'Missing user_id or resume_data'
            }), 400
        
        # Save to database
        resume_id = save_resume_data(user_id, resume_data)
        
        return jsonify({
            'success': True,
            'message': 'Resume saved successfully',
            'resume_id': resume_id
        })
        
    except Exception as e:
        print(f"Error in save_resume: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/register', methods=['POST'])
def register():
    """
    API endpoint for user registration
    """
    try:
        data = request.json
        user_data = {
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name', ''),
            'email': data.get('email'),
            'password_hash': data.get('password'),  # In production, hash this!
            'is_demo': data.get('is_demo', False)
        }
        
        user_id = save_user_registration(user_data)
        
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user_id': user_id
        })
        
    except Exception as e:
        print(f"Error in register: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/login', methods=['POST'])
def login_user():
    """
    API endpoint for user login
    """
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        print(f"Login attempt: {email}")
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check in users table
        cur.execute("""
            SELECT user_id, first_name, last_name, email 
            FROM users 
            WHERE email = %s AND password_hash = %s
        """, (email, password))
        
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user:
            print(f"Login successful for user_id: {user[0]}")
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'user_id': user[0],
                'name': f"{user[1]} {user[2]}" if user[2] else user[1],
                'email': user[3]
            })
        else:
            print(f"Login failed for email: {email}")
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
            
    except Exception as e:
        print(f"Error in login: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/get-jobs', methods=['GET'])
def get_jobs():
    """
    API endpoint to get all jobs with must-have and nice-to-have skills
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Updated query with correct column names from your database
        cur.execute("""
            SELECT job_id, job_title, company, location_city, location_state, location_country, location_full,
                   job_type, experience_level, salary_min, salary_max, description,
                   must_have_skills, nice_to_have_skills
            FROM jobs
            WHERE is_active = true
            ORDER BY posted_date DESC
        """)
        
        jobs = cur.fetchall()
        cur.close()
        conn.close()
        
        job_list = []
        for job in jobs:
            # Combine location parts into a single string for frontend
            location_parts = []
            if job[3]:  # city
                location_parts.append(job[3])
            if job[4]:  # state
                location_parts.append(job[4])
            if job[5]:  # country
                location_parts.append(job[5])
            
            location_str = ', '.join(location_parts) if location_parts else (job[6] if job[6] else 'Remote')
            
            job_list.append({
                'job_id': job[0],
                'job_title': job[1],
                'company': job[2],
                'location': location_str,
                'location_city': job[3],
                'location_state': job[4],
                'location_country': job[5],
                'location_full': job[6],
                'job_type': job[7],
                'experience_level': job[8],
                'salary_min': job[9],
                'salary_max': job[10],
                'description': job[11],
                'must_have_skills': job[12] if job[12] else [],
                'nice_to_have_skills': job[13] if job[13] else []
            })
        
        return jsonify({
            'success': True,
            'jobs': job_list
        })
        
    except Exception as e:
        print(f"Error in get_jobs: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/get-recommendations/<int:user_id>', methods=['GET'])
def get_recommendations(user_id):
    """
    API endpoint to get personalized job recommendations using Algorithm 2
    """
    try:
        # Get user's resume data from database
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get user's skills and degree
        cur.execute("""
            SELECT skills, full_name
            FROM resumes
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 1
        """, (user_id,))
        
        user_resume = cur.fetchone()
        
        # Get user's degree from education table
        cur.execute("""
            SELECT degree, field_of_study
            FROM education e
            JOIN resumes r ON e.resume_id = r.resume_id
            WHERE r.user_id = %s
            LIMIT 1
        """, (user_id,))
        
        user_education = cur.fetchone()
        
        # Get all jobs with correct column names
        cur.execute("""
            SELECT job_id, job_title, company, location_city, location_state, location_country, location_full,
                   job_type, experience_level, salary_min, salary_max, description,
                   must_have_skills, nice_to_have_skills
            FROM jobs
            WHERE is_active = true
        """)
        
        all_jobs = cur.fetchall()
        cur.close()
        conn.close()
        
        # Prepare user data for algorithm
        user_skills = user_resume[0] if user_resume and user_resume[0] else []
        user_degree = {
            'has_degree': user_education is not None,
            'degree_type': user_education[0] if user_education else None,
            'field': user_education[1] if user_education else None
        }
        
        # Prepare jobs list for algorithm
        jobs_list = []
        for job in all_jobs:
            # Combine location for display
            location_parts = []
            if job[3]:
                location_parts.append(job[3])
            if job[4]:
                location_parts.append(job[4])
            if job[5]:
                location_parts.append(job[5])
            location_str = ', '.join(location_parts) if location_parts else (job[6] if job[6] else 'Remote')
            
            jobs_list.append({
                'job_id': job[0],
                'job_title': job[1],
                'company': job[2],
                'location': location_str,
                'job_type': job[7],
                'experience_level': job[8],
                'salary_min': job[9],
                'salary_max': job[10],
                'description': job[11],
                'must_have_skills': job[12] if job[12] else [],
                'nice_to_have_skills': job[13] if job[13] else []
            })
        
        # Use Algorithm 2 to get recommendations
        recommendations = get_job_recommendations_with_details(
            user_id, user_skills, user_degree, jobs_list
        )
        
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
        
    except Exception as e:
        print(f"Error in get_recommendations: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/calculate-match', methods=['POST'])
def calculate_match():
    """
    API endpoint to calculate match score for a specific job using Algorithm 2.1
    """
    try:
        data = request.json
        user_skills = data.get('user_skills', [])
        user_degree = data.get('user_degree', {'has_degree': False})
        must_have = data.get('must_have_skills', [])
        nice_to_have = data.get('nice_to_have_skills', [])
        
        score = calculate_match_score(user_skills, user_degree, must_have, nice_to_have)
        
        # Determine match level
        if score >= 90:
            level = "Excellent Match"
        elif score >= 75:
            level = "Good Match"
        elif score >= 60:
            level = "Decent Match"
        else:
            level = "Basic Match"
        
        return jsonify({
            'success': True,
            'match_score': score,
            'match_level': level
        })
        
    except Exception as e:
        print(f"Error in calculate_match: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ============================================
# UPDATED: get_user_resume with projects
# ============================================
@app.route('/api/get-user-resume/<int:user_id>', methods=['GET'])
def get_user_resume(user_id):
    """
    API endpoint to get a user's resume data for dashboard
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get main resume data
        cur.execute("""
            SELECT resume_id, full_name, email, phone_numbers, address_full, 
                   linkedin_url, github_url, professional_summary, 
                   skills, experience_level, created_at, resume_score
            FROM resumes
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 1
        """, (user_id,))
        
        resume = cur.fetchone()
        
        if not resume:
            return jsonify({
                'success': True,
                'has_resume': False
            })
        
        # Handle phone_numbers which is an array
        phone_value = resume[3]
        phone_display = phone_value[0] if phone_value and len(phone_value) > 0 else ''
        
        resume_data = {
            'resume_id': resume[0],
            'full_name': resume[1],
            'email': resume[2],
            'phone': phone_display,
            'location': resume[4] if resume[4] else '',
            'linkedin': resume[5],
            'github': resume[6],
            'summary': resume[7],
            'skills': resume[8] if resume[8] else [],
            'experience_level': resume[9],
            'created_at': resume[10].strftime('%Y-%m-%d') if resume[10] else None,
            'resume_score': resume[11] if resume[11] else 70
        }
        
        # Get education
        cur.execute("""
            SELECT degree, university, location_full, field_of_study,
                   start_date, end_date, is_ongoing, gpa, achievements
            FROM education
            WHERE resume_id = %s
            ORDER BY start_date DESC
        """, (resume[0],))
        
        education = []
        for edu in cur.fetchall():
            education.append({
                'degree': edu[0],
                'university': edu[1],
                'location': edu[2],
                'field': edu[3],
                'start_date': edu[4].strftime('%Y-%m') if edu[4] else None,
                'end_date': edu[5].strftime('%Y-%m') if edu[5] else None,
                'is_ongoing': edu[6],
                'gpa': edu[7],
                'achievements': edu[8]
            })
        
        # Get work experience
        cur.execute("""
            SELECT job_title, company, location_full, start_date, end_date,
                   is_current, description, technologies_used
            FROM work_experience
            WHERE resume_id = %s
            ORDER BY start_date DESC
        """, (resume[0],))
        
        experience = []
        for exp in cur.fetchall():
            experience.append({
                'job_title': exp[0],
                'company': exp[1],
                'location': exp[2],
                'start_date': exp[3].strftime('%Y-%m') if exp[3] else None,
                'end_date': exp[4].strftime('%Y-%m') if exp[4] else None,
                'is_current': exp[5],
                'description': exp[6],
                'skills': exp[7]
            })
        
        # Get projects
        cur.execute("""
            SELECT project_title, description, technologies_used,
                   role, project_link, duration_months
            FROM projects
            WHERE resume_id = %s
        """, (resume[0],))
        
        projects = []
        for proj in cur.fetchall():
            projects.append({
                'title': proj[0],
                'description': proj[1],
                'technologies': proj[2],
                'role': proj[3],
                'link': proj[4],
                'duration': proj[5]
            })
        
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'has_resume': True,
            'resume_data': resume_data,
            'education': education,
            'experience': experience,
            'projects': projects
        })
        
    except Exception as e:
        print(f"Error in get_user_resume: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/apply-job', methods=['POST'])
def apply_to_job():
    """
    API endpoint when user applies for a job
    """
    try:
        data = request.json
        user_id = data.get('user_id')
        job_id = data.get('job_id')
        match_score = data.get('match_score', 0)
        
        application_id = save_job_application(user_id, job_id, match_score)
        
        return jsonify({
            'success': True,
            'message': 'Application submitted successfully',
            'application_id': application_id
        })
        
    except Exception as e:
        print(f"Error in apply_to_job: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ============================================
# UPDATED: get_user_applications
# ============================================
@app.route('/api/get-applications/<int:user_id>', methods=['GET'])
def get_user_applications(user_id):
    """
    API endpoint to get a user's job applications
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT a.application_id, a.job_id, a.applied_date, a.match_score,
                   j.job_title, j.company
            FROM applications a
            JOIN jobs j ON a.job_id = j.job_id
            WHERE a.user_id = %s
            ORDER BY a.applied_date DESC
        """, (user_id,))
        
        applications = []
        for app in cur.fetchall():
            applications.append({
                'application_id': app[0],
                'job_id': app[1],
                'applied_date': app[2].strftime('%Y-%m-%d') if app[2] else None,
                'match_score': app[3],
                'job_title': app[4],
                'company': app[5]
            })
        
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'applications': applications
        })
        
    except Exception as e:
        print(f"Error in get_user_applications: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume_file():
    """
    API endpoint for uploading and parsing resume file using Algorithm 1
    """
    try:
        print("=" * 50)
        print("📤 Upload endpoint called")
        print("=" * 50)
        
        # Check if file was uploaded
        if 'resume' not in request.files:
            print("❌ No file in request")
            return jsonify({
                'success': False,
                'message': 'No file uploaded'
            }), 400
        
        file = request.files['resume']
        user_id = request.form.get('user_id')
        
        print(f"📄 File received: {file.filename}")
        print(f"👤 User ID: {user_id}")
        
        # Check if file is selected
        if file.filename == '':
            print("❌ Empty filename")
            return jsonify({
                'success': False,
                'message': 'No file selected'
            }), 400
        
        # Check file type
        if not allowed_file(file.filename):
            print(f"❌ File type not allowed: {file.filename}")
            return jsonify({
                'success': False,
                'message': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save file temporarily
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)
        print(f"💾 File saved to: {file_path}")
        print(f"📏 File size: {os.path.getsize(file_path)} bytes")
        
        # Get file type for parser
        file_type = get_file_type(file.filename)
        print(f"📁 File type detected: {file_type}")
        
        # ============================================
        # ALGORITHM 1: Resume Parsing
        # ============================================
        print(f"📄 Processing resume using Algorithm 1...")
        
        # Parse resume using the updated parser
        parsed_result = parse_resume(file_path, file_type)
        
        # ============================================
        # SAVE TO DATABASE - FIXED CODE
        # ============================================
        if user_id and parsed_result.get('success', False):
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                
                # Get file size
                file_size = os.path.getsize(file_path)
                
                # Prepare parsed data as JSON
                parsed_data_json = json.dumps({
                    'name': parsed_result.get('name', ''),
                    'email': parsed_result.get('email', ''),
                    'phone': parsed_result.get('phone', ''),
                    'skills': parsed_result.get('skills', []),
                    'skills_count': parsed_result.get('skills_count', 0),
                    'degree_info': parsed_result.get('degree_info', {})
                })
                
                # 1. Save to uploaded_resume_files table
                cur.execute("""
                    INSERT INTO uploaded_resume_files 
                    (user_id, file_name, file_type, file_size_bytes, parsed_data, file_path)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING upload_id
                """, (
                    int(user_id),
                    file.filename,
                    file_type,
                    file_size,
                    parsed_data_json,
                    file_path
                ))
                
                upload_id = cur.fetchone()[0]
                print(f"✅ Saved to uploaded_resume_files with upload_id: {upload_id}")
                
                # 2. Save to RESUMES table
                skills_list = parsed_result.get('skills', [])
                degree_info = parsed_result.get('degree_info', {})
                degree_name = degree_info.get('degree_name', '')
                degree_field = degree_info.get('field', '')
                user_name = parsed_result.get('name', '')
                user_email = parsed_result.get('email', '')
                user_phone = parsed_result.get('phone', '')
                
                # Insert into resumes table
                cur.execute("""
                    INSERT INTO resumes 
                    (user_id, full_name, email, phone_numbers, skills, resume_score)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING resume_id
                """, (
                    int(user_id),
                    user_name if user_name else f"User_{user_id}",
                    user_email if user_email else f"user{user_id}@example.com",
                    [user_phone] if user_phone else [],
                    skills_list,
                    70
                ))
                
                resume_id = cur.fetchone()[0]
                print(f"✅ Saved to resumes table with resume_id: {resume_id}")
                print(f"   - Skills found: {len(skills_list)}")
                
                # 3. Save education to education table if degree found
                if degree_name:
                    # Use a default university name if not extracted
                    university_name = degree_info.get('university', 'Not Specified')
                    cur.execute("""
                        INSERT INTO education 
                        (resume_id, degree, university, field_of_study)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        resume_id,
                        degree_name,
                        university_name if university_name else 'Not Specified',
                        degree_field if degree_field else ''
                    ))
                    print(f"✅ Saved education: {degree_name}")
                else:
                    print(f"⚠️ No degree found, skipping education entry")
                
                conn.commit()
                print(f"✅ ALL DATA SAVED SUCCESSFULLY!")
                
                cur.close()
                conn.close()
                
            except Exception as db_error:
                print(f"⚠️ Database save error: {db_error}")
                traceback.print_exc()
                # Don't fail the whole request if DB save fails
        # ============================================
        # END OF DATABASE SAVE CODE
        # ============================================
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
            print(f"🗑️ Temporary file deleted")
        except:
            pass
        
        if not parsed_result.get('success', False):
            return jsonify({
                'success': False,
                'message': parsed_result.get('error', 'Failed to parse resume')
            }), 500
        
        # Prepare response data
        response_data = {
            'success': True,
            'message': 'Resume parsed and saved successfully!',
            'parsed_data': {
                'full_name': parsed_result.get('name', ''),
                'email': parsed_result.get('email', ''),
                'phone': parsed_result.get('phone', ''),
                'skills': parsed_result.get('skills', []),
                'skills_count': parsed_result.get('skills_count', 0),
                'degree_info': parsed_result.get('degree_info', {'has_degree': False})
            }
        }
        
        print(f"✅ Sending response with {response_data['parsed_data']['skills_count']} skills")
        return jsonify(response_data)
        
    except Exception as e:
        print(f"❌ Error in upload_resume_file: {e}")
        traceback.print_exc()
        # Clean up file if it exists
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

        
# ============================================
# Test Routes
# ============================================

@app.route('/api/test')
def test():
    return jsonify({
        'status': 'success',
        'message': 'Flask backend is running!',
        'algorithms': {
            'algorithm_1': 'Resume Information Extraction',
            'algorithm_1.1': 'Text Extraction',
            'algorithm_1.2': 'Skills Extraction',
            'algorithm_1.3': 'Degree Extraction',
            'algorithm_2': 'Job Recommendation System',
            'algorithm_2.1': 'Match Score Calculation',
            'algorithm_2.2': 'Job Recommendation',
            'algorithm_2.3': 'Find Missing Skills'
        },
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/api/test-parser', methods=['POST'])
def test_parser():
    """
    Test endpoint for resume parser with sample text
    """
    try:
        data = request.json
        sample_text = data.get('text', """
        John Doe
        john@example.com | +1 234 567 8900
        
        EDUCATION
        Bachelor of Technology in Computer Science
        University Name, 2020-2024
        GPA: 3.8/4.0
        
        SKILLS
        Technical Skills: Python, JavaScript, React, Node.js, MongoDB
        Soft Skills: Communication, Teamwork, Problem Solving
        
        EXPERIENCE
        • Software Developer Intern at Tech Company (2023)
          - Developed web applications using React and Node.js
          - Implemented REST APIs
        """)
        
        # Test Algorithm 1.2
        skills = extract_skills(sample_text)
        
        # Test Algorithm 1.3
        degree = extract_degree(sample_text)
        
        return jsonify({
            'success': True,
            'message': 'Parser test successful',
            'extracted_skills': skills,
            'skills_count': len(skills),
            'degree_info': degree
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ============================================
# Run the Application
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 AI Resume Builder Backend Starting...")
    print("=" * 60)
    print("📍 Server will run at: http://127.0.0.1:5000")
    print("📍 Press CTRL+C to stop")
    print("=" * 60)
    print("\n📋 Available Endpoints:")
    print("   - GET  /                 - Home page")
    print("   - GET  /api/test         - Test API")
    print("   - POST /api/register     - User registration")
    print("   - POST /api/login        - User login")
    print("   - POST /api/save-resume  - Save resume data")
    print("   - POST /api/upload-resume - Upload & parse resume (Algorithm 1)")
    print("   - POST /api/analyze-skills - Analyze skills (Algorithm 1.2)")
    print("   - GET  /api/get-jobs     - Get all jobs")
    print("   - GET  /api/get-recommendations/<user_id> - Get job recommendations (Algorithm 2)")
    print("   - POST /api/calculate-match - Calculate match score (Algorithm 2.1)")
    print("   - POST /api/apply-job    - Apply to job")
    print("   - GET  /api/get-user-resume/<user_id> - Get user resume")
    print("   - GET  /api/get-applications/<user_id> - Get user applications")
    print("=" * 60)
    
    app.run(debug=True, port=5000)