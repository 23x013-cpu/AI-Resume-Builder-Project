# resume_parser.py
import re
import os
import PyPDF2
import docx
import pdfplumber
from typing import List, Dict, Any

# Skills Database
SKILLS_DATABASE = [
    'python', 'java', 'javascript', 'typescript', 'c++', 'c', 'c#', 'ruby', 'php', 'swift', 
    'kotlin', 'go', 'rust', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'bash',
    'react', 'angular', 'vue', 'node.js', 'nodejs', 'express', 'django', 'flask', 'spring',
    'spring boot', 'asp.net', 'laravel', 'rails', 'jquery', 'bootstrap', 'tailwind',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'matplotlib',
    'mysql', 'postgresql', 'mongodb', 'oracle', 'sqlite', 'redis', 'elasticsearch',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github',
    'machine learning', 'deep learning', 'nlp', 'data science', 'communication', 'leadership',
    'teamwork', 'problem solving', 'critical thinking', 'agile', 'scrum', 'project management',
    'flask', 'django', 'rest api', 'graphql', 'redux', 'next.js', 'vue.js', 'tailwind css'
]

# ============================================
# COMPLETE TEXT EXTRACTION - READS ENTIRE FILE
# ============================================

def extract_text_from_pdf(file_path: str) -> str:
    """Extract COMPLETE text from PDF file - ALL PAGES"""
    text = ""
    try:
        # Method 1: Using pdfplumber (better for complex PDFs)
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            print(f"📄 PDF has {total_pages} pages")
            
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                    print(f"   Page {page_num}: {len(page_text)} characters extracted")
                else:
                    print(f"   Page {page_num}: No text found")
        
        # If pdfplumber got nothing, try PyPDF2 as fallback
        if len(text.strip()) < 100:
            print("⚠️ pdfplumber extracted little text, trying PyPDF2...")
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                total_pages = len(reader.pages)
                print(f"📄 PyPDF2: {total_pages} pages")
                
                for page_num, page in enumerate(reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        print(f"   Page {page_num}: {len(page_text)} characters extracted")
        
        print(f"✅ PDF TOTAL extracted: {len(text)} characters")
        
    except Exception as e:
        print(f"❌ PDF error: {e}")
    
    return text

def extract_text_from_docx(file_path: str) -> str:
    """Extract COMPLETE text from DOCX file"""
    text = ""
    try:
        doc = docx.Document(file_path)
        total_paragraphs = len(doc.paragraphs)
        print(f"📄 DOCX has {total_paragraphs} paragraphs")
        
        for para_num, para in enumerate(doc.paragraphs, 1):
            if para.text:
                text += para.text + "\n"
        
        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        text += cell.text + "\n"
        
        print(f"✅ DOCX TOTAL extracted: {len(text)} characters")
        
    except Exception as e:
        print(f"❌ DOCX error: {e}")
    
    return text

def extract_text_from_txt(file_path: str) -> str:
    """Extract COMPLETE text from text file"""
    text = ""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        print(f"✅ TXT extracted: {len(text)} characters")
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
            print(f"✅ TXT extracted (latin-1): {len(text)} characters")
        except Exception as e:
            print(f"❌ TXT error: {e}")
    except Exception as e:
        print(f"❌ TXT error: {e}")
    
    return text

# ============================================
# SKILLS EXTRACTION - FROM ENTIRE TEXT
# ============================================

def extract_skills(text: str) -> List[str]:
    """
    Extract skills by searching the ENTIRE text for skill keywords
    This function name is kept for compatibility with app.py
    """
    skills = []
    text_lower = text.lower()
    
    print(f"\n🔍 Searching entire text ({len(text)} characters) for skills...")
    
    for skill in SKILLS_DATABASE:
        # Check if skill appears as a whole word
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            skills.append(skill)
            print(f"   Found: {skill}")
    
    # Remove duplicates while preserving order
    seen = set()
    unique_skills = []
    for skill in skills:
        if skill.lower() not in seen:
            seen.add(skill.lower())
            unique_skills.append(skill)
    
    print(f"\n🎯 TOTAL SKILLS FOUND: {len(unique_skills)}")
    return unique_skills

# ============================================
# DEGREE EXTRACTION - FROM ENTIRE TEXT
# ============================================

def extract_degree(text: str) -> Dict[str, Any]:
    """
    Extract degree information by searching the ENTIRE text
    This function name is kept for compatibility with app.py
    """
    result = {
        'has_degree': False,
        'degree_type': None,
        'degree_name': None,
        'field': None,
        'university': None
    }
    
    text_lower = text.lower()
    
    print("\n🎓 Searching entire text for degree information...")
    
    # Degree patterns
    degree_patterns = [
        (r'b\.?tech', 'bachelor'), (r'b\.?e\.?', 'bachelor'), (r'bachelor', 'bachelor'),
        (r'b\.?sc', 'bachelor'), (r'b\.?a\.?', 'bachelor'), (r'b\.?com', 'bachelor'),
        (r'm\.?tech', 'master'), (r'm\.?e\.?', 'master'), (r'master', 'master'),
        (r'm\.?sc', 'master'), (r'mba', 'master'), (r'ph\.?d', 'doctorate'),
        (r'phd', 'doctorate'), (r'doctor of', 'doctorate'),
        (r'bachelor of', 'bachelor'), (r'master of', 'master')
    ]
    
    for pattern, degree_type in degree_patterns:
        match = re.search(pattern, text_lower)
        if match:
            result['has_degree'] = True
            result['degree_type'] = degree_type
            print(f"   Found degree pattern: {pattern}")
            
            # Get surrounding context (100 chars before and after)
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 200)
            context = text[start:end]
            
            # Try to extract full degree name
            lines = text.split('\n')
            for line in lines:
                if re.search(pattern, line.lower()):
                    result['degree_name'] = line.strip()
                    print(f"   Degree name: {result['degree_name']}")
                    break
            
            # Extract field of study
            field_match = re.search(r'(?:in|of)\s+([A-Za-z\s]+)', context, re.IGNORECASE)
            if field_match:
                result['field'] = field_match.group(1).strip()
                print(f"   Field: {result['field']}")
            
            # Extract university
            uni_patterns = [
                r'university\s+of\s+([A-Za-z\s]+)',
                r'([A-Za-z\s]+)\s+university',
                r'([A-Za-z\s]+)\s+college',
                r'([A-Za-z\s]+)\s+institute'
            ]
            
            for uni_pattern in uni_patterns:
                uni_match = re.search(uni_pattern, context, re.IGNORECASE)
                if uni_match:
                    result['university'] = uni_match.group(1).strip()
                    print(f"   University: {result['university']}")
                    break
            
            break
    
    if not result['has_degree']:
        print("   No degree found in resume")
    
    return result

# ============================================
# PERSONAL DETAILS EXTRACTION
# ============================================

def extract_name(text: str) -> str:
    """Extract name from first few lines (usually at top of resume)"""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Skip lines that look like headers
    skip_words = ['resume', 'curriculum', 'vitae', 'cv', 'contact', 'email', 'phone', 'address']
    
    for line in lines[:15]:  # Check first 15 lines
        line_lower = line.lower()
        if not any(skip in line_lower for skip in skip_words):
            # Check if line looks like a name (contains letters, maybe spaces)
            if re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+$', line):
                return line
    
    # If no clear name found, return first non-empty line
    for line in lines[:5]:
        if line and len(line) < 50 and not any(skip in line.lower() for skip in skip_words):
            return line
    
    return ""

def extract_email(text: str) -> str:
    """Extract email address"""
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(pattern, text)
    return match.group() if match else None

def extract_phone(text: str) -> str:
    """Extract phone number"""
    patterns = [
        r'\b\d{10}\b',  # 10 digits
        r'\+?\d{1,3}[-.\s]?\d{10}',  # With country code
        r'\(\d{3}\)\s*\d{3}-\d{4}'  # (123) 456-7890
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group()
    
    return None

# ============================================
# MAIN PARSING FUNCTION
# ============================================

def parse_resume(file_path: str, file_type: str) -> Dict[str, Any]:
    """
    Complete function to parse a resume file
    - Reads ENTIRE file
    - Extracts skills from entire text
    - Extracts degree from entire text
    """
    print("\n" + "="*60)
    print("📄 PARSING RESUME - READING ENTIRE FILE")
    print("="*60)
    print(f"File: {file_path}")
    print(f"File type: {file_type}")
    print(f"File size: {os.path.getsize(file_path)} bytes")
    
    # Extract text from entire file based on type
    text = ""
    
    if file_type == 'pdf':
        text = extract_text_from_pdf(file_path)
    elif file_type == 'docx':
        text = extract_text_from_docx(file_path)
    elif file_type == 'txt':
        text = extract_text_from_txt(file_path)
    else:
        # Try all methods
        text = extract_text_from_pdf(file_path)
        if len(text.strip()) < 100:
            text = extract_text_from_docx(file_path)
    
    if not text or len(text.strip()) < 50:
        return {'success': False, 'error': 'Could not extract text from file'}
    
    print("\n📝 ENTIRE FILE READ SUCCESSFULLY!")
    print(f"   Total characters: {len(text)}")
    print(f"   Total lines: {len(text.split(chr(10)))}")
    
    print("\n📄 FIRST 500 CHARACTERS OF FILE:")
    print("-"*40)
    print(text[:500])
    print("-"*40)
    
    print("\n📄 LAST 500 CHARACTERS OF FILE:")
    print("-"*40)
    print(text[-500:] if len(text) > 500 else text)
    print("-"*40)
    
    # Extract all information from the ENTIRE text
    name = extract_name(text)
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text)
    degree = extract_degree(text)
    
    result = {
        'success': True,
        'name': name,
        'email': email,
        'phone': phone,
        'skills': skills,
        'skills_count': len(skills),
        'degree_info': degree
    }
    
    print("\n" + "="*60)
    print("✅ PARSING COMPLETE")
    print("="*60)
    print(f"Name: {name}")
    print(f"Email: {email}")
    print(f"Phone: {phone}")
    print(f"Skills Found: {skills}")
    print(f"Skills Count: {len(skills)}")
    print(f"Degree: {degree}")
    print("="*60)
    
    return result