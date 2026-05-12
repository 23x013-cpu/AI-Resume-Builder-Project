# job_matcher.py
from typing import List, Dict, Any
import math

# ============================================
# ALGORITHM 2.1: MATCH SCORE CALCULATION
# ============================================

def calculate_match_score(user_skills: List[str], user_degree: Dict[str, Any], 
                         must_have_skills: List[str], nice_to_have_skills: List[str]) -> int:
    """
    Algorithm: Calculate_Match_Score(User U, Job J)
    
    Total Match Score (TMS) = (MS + NS + EB) ≤ 100
    
    Where:
    MS = Must-Have Skills Score = Σ [15 × I(skill ∈ User_Skills)]
    NS = Nice-to-Have Skills Score = Σ [5 × I(skill ∈ User_Skills)]
    EB = Education Bonus = 20 × I(User.degree ≠ NULL)
    """
    score = 0
    
    # Convert user skills to lowercase for case-insensitive matching
    user_skills_lower = [skill.lower() for skill in user_skills]
    
    # Check Must-Have Skills (15 points each)
    must_have_matches = 0
    for skill in must_have_skills:
        if skill.lower() in user_skills_lower:
            score += 15
            must_have_matches += 1
    
    # Check Nice-to-Have Skills (5 points each)
    nice_to_have_matches = 0
    for skill in nice_to_have_skills:
        if skill.lower() in user_skills_lower:
            score += 5
            nice_to_have_matches += 1
    
    # Education Bonus (20 points)
    if user_degree.get('has_degree', False):
        score += 20
    
    # Ensure score doesn't exceed 100
    score = min(score, 100)
    
    return score

# ============================================
# HELPER FUNCTION: CALCULATE MATCHED SKILLS (ADDED)
# ============================================

def calculate_matched_skills(user_skills: List[str], job_skills: List[str]) -> List[str]:
    """
    Helper function to find which skills from a job match the user's skills
    """
    user_skills_lower = [s.lower() for s in user_skills]
    matched = []
    
    for skill in job_skills:
        if skill.lower() in user_skills_lower:
            matched.append(skill)
    
    return matched

# ============================================
# ALGORITHM 2.2: JOB RECOMMENDATION ALGORITHM
# ============================================

def recommend_jobs(user_skills: List[str], user_degree: Dict[str, Any], 
                  all_jobs: List[Dict[str, Any]], threshold: int = 50) -> List[Dict[str, Any]]:
    """
    Algorithm: Recommend_Jobs(User U, Job_Database DB[])
    Returns unique jobs sorted by match score
    """
    recommendations = []
    seen_job_ids = set()  # Track unique jobs
    
    for job in all_jobs:
        job_id = job.get('job_id')
        
        # Skip if we've already seen this job
        if job_id in seen_job_ids:
            continue
            
        score = calculate_match_score(
            user_skills,
            user_degree,
            job.get('must_have_skills', []),
            job.get('nice_to_have_skills', [])
        )
        
        if score >= threshold:
            seen_job_ids.add(job_id)
            missing_skills = find_missing_skills(
                user_skills,
                job.get('must_have_skills', []),
                job.get('nice_to_have_skills', [])
            )
            
            recommendations.append({
                'job': job,
                'match_score': score,
                'missing_skills': missing_skills,
                'must_have_matched': calculate_matched_skills(user_skills, job.get('must_have_skills', [])),
                'nice_to_have_matched': calculate_matched_skills(user_skills, job.get('nice_to_have_skills', []))
            })
    
    # Sort by match score
    recommendations.sort(key=lambda x: x['match_score'], reverse=True)
    return recommendations
    
# ============================================
# ALGORITHM 2.3: FIND MISSING SKILLS
# ============================================

def find_missing_skills(user_skills: List[str], 
                       must_have_skills: List[str], 
                       nice_to_have_skills: List[str]) -> List[Dict[str, Any]]:
    """
    Algorithm: Find_Missing_Skills(User_Skills[], Must_Have[], Nice_To_Have[])
    
    Returns list of missing skills with type and penalty
    """
    missing_skills = []
    user_skills_lower = [skill.lower() for skill in user_skills]
    
    # Check Must-Have Skills
    for skill in must_have_skills:
        if skill.lower() not in user_skills_lower:
            missing_skills.append({
                'skill': skill,
                'type': 'must_have',
                'penalty': 15
            })
    
    # Check Nice-to-Have Skills
    for skill in nice_to_have_skills:
        if skill.lower() not in user_skills_lower:
            missing_skills.append({
                'skill': skill,
                'type': 'nice_to_have',
                'penalty': 5
            })
    
    return missing_skills

# ============================================
# ADDITIONAL HELPER FUNCTIONS
# ============================================

def get_job_recommendations_with_details(user_id: int, user_skills: List[str], 
                                         user_degree: Dict[str, Any], 
                                         all_jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Get comprehensive job recommendations with analysis
    """
    # Get recommendations using Algorithm 2.2
    recommendations = recommend_jobs(user_skills, user_degree, all_jobs)
    
    # Calculate statistics
    total_jobs = len(all_jobs)
    matched_jobs = len(recommendations)
    
    if matched_jobs > 0:
        avg_match_score = sum(r['match_score'] for r in recommendations) / matched_jobs
        best_match = recommendations[0]['match_score'] if recommendations else 0
    else:
        avg_match_score = 0
        best_match = 0
    
    # Group by experience level
    jobs_by_level = {}
    for rec in recommendations:
        level = rec['job'].get('experience_level', 'unknown')
        if level not in jobs_by_level:
            jobs_by_level[level] = []
        jobs_by_level[level].append(rec)
    
    # Find most common missing skills
    missing_skills_counter = {}
    for rec in recommendations:
        for missing in rec['missing_skills']:
            skill = missing['skill']
            missing_skills_counter[skill] = missing_skills_counter.get(skill, 0) + 1
    
    # Sort missing skills by frequency
    top_missing_skills = sorted(missing_skills_counter.items(), 
                               key=lambda x: x[1], reverse=True)[:5]
    
    result = {
        'user_id': user_id,
        'total_jobs_analyzed': total_jobs,
        'matched_jobs_count': matched_jobs,
        'match_rate': round((matched_jobs / total_jobs * 100), 2) if total_jobs > 0 else 0,
        'average_match_score': round(avg_match_score, 2),
        'best_match_score': best_match,
        'recommendations': recommendations[:10],  # Top 10 recommendations
        'jobs_by_experience_level': jobs_by_level,
        'top_missing_skills': [{'skill': s, 'count': c} for s, c in top_missing_skills],
        'skill_summary': {
            'user_skills_count': len(user_skills),
            'has_degree': user_degree.get('has_degree', False),
            'degree_type': user_degree.get('degree_type', None)
        }
    }
    
    return result

def format_match_score_message(score: int) -> str:
    """Return a message based on match score"""
    if score >= 90:
        return "🎯 Excellent Match! You're a perfect fit for this role."
    elif score >= 75:
        return "👍 Good Match! You have most of the required skills."
    elif score >= 60:
        return "📈 Decent Match. Consider adding missing skills to improve."
    else:
        return "📝 Basic Match. Review missing skills to strengthen your profile."

def calculate_skill_gap_analysis(user_skills: List[str], 
                                 target_job_title: str,
                                 all_jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze skill gaps for a specific target job role
    """
    # Find jobs matching the target title
    target_jobs = [job for job in all_jobs 
                   if target_job_title.lower() in job.get('job_title', '').lower()]
    
    if not target_jobs:
        return {
            'found': False,
            'message': f"No jobs found for title: {target_job_title}"
        }
    
    # Collect all required skills for target role
    all_must_have = set()
    all_nice_to_have = set()
    
    for job in target_jobs:
        all_must_have.update(job.get('must_have_skills', []))
        all_nice_to_have.update(job.get('nice_to_have_skills', []))
    
    # Find missing skills
    user_skills_lower = [s.lower() for s in user_skills]
    
    missing_must_have = []
    for skill in all_must_have:
        if skill.lower() not in user_skills_lower:
            missing_must_have.append(skill)
    
    missing_nice_to_have = []
    for skill in all_nice_to_have:
        if skill.lower() not in user_skills_lower:
            missing_nice_to_have.append(skill)
    
    # Calculate potential score if missing skills were added
    current_best_score = 0
    potential_best_score = 0
    
    for job in target_jobs[:3]:  # Check top 3 jobs
        score = calculate_match_score(
            user_skills,
            {'has_degree': True},  # Assume degree exists
            job.get('must_have_skills', []),
            job.get('nice_to_have_skills', [])
        )
        current_best_score = max(current_best_score, score)
        
        # If all missing skills were added
        all_skills = user_skills + missing_must_have + missing_nice_to_have
        potential_score = calculate_match_score(
            all_skills,
            {'has_degree': True},
            job.get('must_have_skills', []),
            job.get('nice_to_have_skills', [])
        )
        potential_best_score = max(potential_best_score, potential_score)
    
    return {
        'found': True,
        'target_role': target_job_title,
        'jobs_analyzed': len(target_jobs),
        'required_skills': {
            'must_have': list(all_must_have),
            'nice_to_have': list(all_nice_to_have)
        },
        'missing_skills': {
            'must_have': missing_must_have,
            'nice_to_have': missing_nice_to_have
        },
        'missing_count': len(missing_must_have) + len(missing_nice_to_have),
        'current_match_score': current_best_score,
        'potential_match_score': potential_best_score,
        'improvement_potential': potential_best_score - current_best_score,
        'recommendations': [
            f"Learn {', '.join(missing_must_have[:3])}" if missing_must_have else "You have all must-have skills!",
            f"Consider adding {', '.join(missing_nice_to_have[:3])} as nice-to-have skills" if missing_nice_to_have else ""
        ]
    }

# ============================================
# Test the matcher
# ============================================
if __name__ == "__main__":
    # Sample user data
    user_skills = ['Python', 'JavaScript', 'React', 'Node.js', 'SQL']
    user_degree = {'has_degree': True, 'degree_type': 'bachelor', 'field': 'Computer Science'}
    
    # Sample jobs (matching your database structure)
    sample_jobs = [
        {
            'job_id': 1,
            'job_title': 'Full Stack Developer',
            'company': 'Google',
            'experience_level': 'mid',
            'must_have_skills': ['React', 'Node.js', 'JavaScript', 'Python'],
            'nice_to_have_skills': ['TypeScript', 'AWS', 'Docker', 'MongoDB']
        },
        {
            'job_id': 2,
            'job_title': 'Machine Learning Engineer',
            'company': 'Microsoft',
            'experience_level': 'mid',
            'must_have_skills': ['Python', 'TensorFlow', 'Machine Learning'],
            'nice_to_have_skills': ['PyTorch', 'AWS', 'SQL', 'Docker']
        },
        {
            'job_id': 3,
            'job_title': 'Frontend Developer',
            'company': 'Flipkart',
            'experience_level': 'entry',
            'must_have_skills': ['React', 'JavaScript', 'CSS', 'HTML'],
            'nice_to_have_skills': ['Redux', 'TypeScript', 'Webpack', 'Jest']
        }
    ]
    
    print("=" * 60)
    print("🧪 Testing Job Recommendation Algorithms")
    print("=" * 60)
    
    print(f"\n👤 User Skills: {user_skills}")
    print(f"🎓 User Degree: {user_degree}")
    
    # Test Algorithm 2.1 - Match Score Calculation
    print("\n" + "=" * 40)
    print("📊 Algorithm 2.1: Match Score Calculation")
    print("=" * 40)
    
    for job in sample_jobs:
        score = calculate_match_score(
            user_skills, 
            user_degree,
            job['must_have_skills'], 
            job['nice_to_have_skills']
        )
        print(f"\n📍 {job['job_title']} at {job['company']}")
        print(f"   Match Score: {score}% - {format_match_score_message(score)}")
    
    # Test Algorithm 2.2 - Job Recommendations
    print("\n" + "=" * 40)
    print("🎯 Algorithm 2.2: Job Recommendations")
    print("=" * 40)
    
    recommendations = recommend_jobs(user_skills, user_degree, sample_jobs)
    
    for i, rec in enumerate(recommendations[:3], 1):
        print(f"\n{i}. {rec['job']['job_title']} at {rec['job']['company']}")
        print(f"   Match Score: {rec['match_score']}%")
        if rec['missing_skills']:
            print(f"   Missing Skills: {[s['skill'] for s in rec['missing_skills'][:3]]}")
    
    # Test Algorithm 2.3 - Find Missing Skills
    print("\n" + "=" * 40)
    print("🔍 Algorithm 2.3: Find Missing Skills")
    print("=" * 40)
    
    for job in sample_jobs[:2]:
        missing = find_missing_skills(
            user_skills,
            job['must_have_skills'],
            job['nice_to_have_skills']
        )
        print(f"\n📍 {job['job_title']}")
        print(f"   Missing Skills: {missing}")
    
    print("\n✅ Algorithm testing complete!")