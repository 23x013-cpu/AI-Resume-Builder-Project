# database.py
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime

# Database connection settings
DB_NAME = "resume_db"
DB_USER = "postgres"  # Change this to your PostgreSQL username
DB_PASSWORD = "harsh"  # Change this to your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"

def get_db_connection():
    """Create and return a database connection"""
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

def save_resume_data(user_id, resume_data):
    """
    Save resume data from finalize page to PostgreSQL
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Get phone as string or empty string
        phone_value = resume_data['personal_details'].get('phone', '')
        
        # 1. Insert into resumes table - USING CORRECT COLUMN NAMES FROM YOUR SCHEMA
        cur.execute("""
            INSERT INTO resumes 
            (user_id, full_name, email, phone_numbers, address_full, linkedin_url, github_url, 
             professional_summary, skills, experience_level, resume_score)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING resume_id
        """, (
            user_id,
            resume_data['personal_details']['full_name'],
            resume_data['personal_details']['email'],
            [phone_value] if phone_value else [],  # Phone as ARRAY - matches your schema
            resume_data['personal_details'].get('location', ''),  # Location goes to address_full
            resume_data['personal_details'].get('linkedin', ''),
            resume_data['personal_details'].get('github', ''),
            resume_data['personal_details'].get('summary', ''),
            resume_data['skills'],  # This is already an array
            resume_data.get('experience_level', ''),
            resume_data.get('resume_score', 85)
        ))
        
        resume_id = cur.fetchone()[0]
        
        # 2. Insert education records - USING location_full (matches your schema)
        for edu in resume_data.get('education', []):
            # Handle dates - convert YYYY-MM to YYYY-MM-01
            start_date = edu.get('start_date')
            if start_date and len(str(start_date)) == 7:  # Format: YYYY-MM
                start_date = str(start_date) + '-01'
            elif not start_date:
                start_date = None
                
            end_date = edu.get('end_date')
            if end_date and len(str(end_date)) == 7 and not edu.get('is_ongoing', False):
                end_date = str(end_date) + '-01'
            elif edu.get('is_ongoing', False):
                end_date = None
            elif not end_date:
                end_date = None
            
            cur.execute("""
                INSERT INTO education 
                (resume_id, degree, university, location_full, field_of_study, 
                 start_date, end_date, is_ongoing, gpa, achievements)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                resume_id,
                edu.get('degree', ''),
                edu.get('university', ''),
                edu.get('location', ''),  # location goes to location_full
                edu.get('field', ''),
                start_date,
                end_date,
                edu.get('is_ongoing', False),
                edu.get('gpa', ''),
                edu.get('achievements', '')
            ))
        
        # 3. Insert work experience records - USING location_full (matches your schema)
        for exp in resume_data.get('work_experience', []):
            # Handle dates - convert YYYY-MM to YYYY-MM-01
            start_date = exp.get('start_date')
            if start_date and len(str(start_date)) == 7:
                start_date = str(start_date) + '-01'
            elif not start_date:
                start_date = None
                
            end_date = exp.get('end_date')
            if end_date and len(str(end_date)) == 7 and not exp.get('is_current', False):
                end_date = str(end_date) + '-01'
            elif exp.get('is_current', False):
                end_date = None
            elif not end_date:
                end_date = None
            
            cur.execute("""
                INSERT INTO work_experience 
                (resume_id, job_title, company, location_full, start_date, end_date, 
                 is_current, description, technologies_used)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                resume_id,
                exp.get('job_title', ''),
                exp.get('company', ''),
                exp.get('location', ''),  # location goes to location_full
                start_date,
                end_date,
                exp.get('is_current', False),
                exp.get('description', ''),
                exp.get('skills', '')
            ))
        
        # 4. Insert project records
        for proj in resume_data.get('projects', []):
            # Handle duration - convert empty string to None (NULL in database)
            duration = proj.get('duration')
            if duration == '' or duration is None:
                duration = None
            else:
                try:
                    duration = int(duration)  # Convert to integer
                except (ValueError, TypeError):
                    duration = None
            
            cur.execute("""
                INSERT INTO projects 
                (resume_id, project_title, description, technologies_used, 
                 role, project_link, duration_months)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                resume_id,
                proj.get('title', ''),
                proj.get('description', ''),
                proj.get('technologies', ''),
                proj.get('role', ''),
                proj.get('link', ''),
                duration
            ))
        
        conn.commit()
        print(f"✅ Resume saved successfully with ID: {resume_id}")
        return resume_id
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error saving resume: {e}")
        import traceback
        traceback.print_exc()  # This will show full error details
        raise e
    finally:
        cur.close()
        conn.close()

def save_user_registration(user_data):
    """
    Save user registration data from login page
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Check if user already exists
        cur.execute("SELECT user_id FROM users WHERE email = %s", (user_data['email'],))
        existing = cur.fetchone()
        
        if existing:
            raise Exception("User with this email already exists")
        
        # Insert new user - USING CORRECT COLUMN NAMES
        # Note: phone_numbers is TEXT[] array, address fields are separate
        cur.execute("""
            INSERT INTO users (first_name, last_name, email, password_hash, is_demo_user)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING user_id
        """, (
            user_data['first_name'],
            user_data.get('last_name', ''),
            user_data['email'],
            user_data['password_hash'],
            user_data.get('is_demo', False)
        ))
        
        user_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ User registered successfully with ID: {user_id}")
        return user_id
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error registering user: {e}")
        raise e
    finally:
        cur.close()
        conn.close()

def save_job_application(user_id, job_id, match_score):
    """
    Save when user applies for a job
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO applications (user_id, job_id, match_score, status)
            VALUES (%s, %s, %s, %s)
            RETURNING application_id
        """, (user_id, job_id, match_score, 'submitted'))
        
        application_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Job application saved with ID: {application_id}")
        return application_id
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error saving application: {e}")
        raise e
    finally:
        cur.close()
        conn.close()

# Test the connection
if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("✅ Connected to PostgreSQL successfully!")
        conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("Please check your database name, username, and password")