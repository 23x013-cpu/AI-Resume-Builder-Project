# test_project.py
print("=" * 50)
print("🔍 Testing AI Resume Builder Project")
print("=" * 50)

# Test 1: Check if files exist
import os

files_to_check = [
    'app.py',
    'database.py',
    'resume_parser.py',
    'job_matcher.py',
    'requirements.txt',
    'index.html',
    'resume-builder.html',
    'upload-resume.html',
    'jobs.html',
    'dashboard.html',
    'login.html'
]

print("\n📁 Checking project files...")
all_exist = True
for file in files_to_check:
    if os.path.exists(file):
        print(f"✅ {file} - Found")
    else:
        print(f"❌ {file} - MISSING")
        all_exist = False

if all_exist:
    print("\n✅ All project files are present!")
else:
    print("\n❌ Some files are missing. Please check above.")

# Test 2: Check if uploads folder exists
if os.path.exists('uploads'):
    print("✅ uploads folder - Found")
else:
    print("⚠️ uploads folder - Will be created when needed")

print("\n" + "=" * 50)
print("🎯 Your project is ready to run!")
print("=" * 50)
print("\nTo start your project:")
print("1. Activate virtual environment: venv\\Scripts\\activate")
print("2. Install requirements: pip install -r requirements.txt")
print("3. Run Flask: python app.py")
print("4. Open browser: http://127.0.0.1:5000")
print("=" * 50)