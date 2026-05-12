// ==================== GLOBAL VARIABLES ====================
let currentUser = null;

// ==================== USER MANAGEMENT ====================
function getUserData() {
    return {
        name: localStorage.getItem('currentUserName') || '',
        email: localStorage.getItem('currentUserEmail') || '',
        userId: localStorage.getItem('user_id'),
        isLoggedIn: localStorage.getItem('isLoggedIn') === 'true',
        isNewUser: localStorage.getItem('isNewUser') === 'true',
        isDemoUser: localStorage.getItem('currentUserEmail') === 'demo@example.com'
    };
}
 
function updateNavbarForAllPages() {
    const userData = getUserData();
    const userNavSection = document.getElementById('userNavSection');
    const loginButtonNav = document.getElementById('loginButtonNav');
    const userAvatarNav = document.getElementById('userAvatarNav');
    const userNameNav = document.getElementById('userNameNav');
    
    if (userNavSection && loginButtonNav) {
        if (userData.isLoggedIn && userData.name && userData.userId) {
            // Show user section, hide login button
            userNavSection.style.display = 'flex';
            loginButtonNav.style.display = 'none';
            
            if (userAvatarNav) {
                userAvatarNav.textContent = userData.name.charAt(0).toUpperCase();
            }
            
            if (userNameNav) {
                userNameNav.textContent = userData.name;
            }
        } else {
            // Show login button, hide user section
            userNavSection.style.display = 'none';
            loginButtonNav.style.display = 'inline-block';
        }
    }
}

function logoutUser() {
    if (confirm('Are you sure you want to logout?')) {
        // Clear all user data from localStorage
        localStorage.removeItem('currentUserName');
        localStorage.removeItem('currentUserEmail');
        localStorage.removeItem('user_id');
        localStorage.removeItem('isLoggedIn');
        localStorage.removeItem('userRegisteredAt');
        localStorage.removeItem('isNewUser');
        localStorage.removeItem('newUserFlag');
        localStorage.removeItem('userResumeData');
        localStorage.removeItem('last_resume_id');
        
        // Clear sessionStorage as well
        sessionStorage.clear();
        
        // Update navbar and redirect
        updateNavbarForAllPages();
        
        // Show logout message
        alert('You have been logged out successfully!');
        
        // Redirect to home page
        window.location.href = 'index.html';
    }
}

function checkAuth(redirectToLogin = true) {
    const userData = getUserData();
    
    if (!userData.isLoggedIn && redirectToLogin) {
        // Redirect to login if not logged in
        window.location.href = 'login.html?message=Please login to access this page&type=error';
        return false;
    }
    
    return userData.isLoggedIn;
}

// ==================== MOBILE MENU ====================
function initMobileMenu() {
    const menuToggle = document.querySelector('.menu-toggle');
    const navLinks = document.querySelector('.nav-links');
    
    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', function() {
            navLinks.classList.toggle('active');
            menuToggle.innerHTML = navLinks.classList.contains('active')
                ? '<i class="fas fa-times"></i>'
                : '<i class="fas fa-bars"></i>';
        });
        
        // Close mobile menu when clicking on a link
        navLinks.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navLinks.classList.remove('active');
                menuToggle.innerHTML = '<i class="fas fa-bars"></i>';
            });
        });
    }
}

// ==================== SKILLS MANAGEMENT ====================
function initSkillsManagement() {
    const skillInput = document.getElementById('skillInput');
    const addSkillBtn = document.getElementById('addSkillBtn');
    const skillsContainer = document.getElementById('skillsContainer');
    
    if (skillInput && addSkillBtn && skillsContainer) {
        // Add skill on button click
        addSkillBtn.addEventListener('click', addSkill);
        
        // Add skill on Enter key
        skillInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                addSkill();
            }
        });
        
        // Add multiple skills from comma-separated input
        skillInput.addEventListener('blur', function() {
            const skills = this.value.split(',').map(s => s.trim()).filter(s => s.length > 0);
            if (skills.length > 1) {
                skills.forEach(skill => {
                    if (!skillExists(skill)) {
                        addSkillToContainer(skill);
                    }
                });
                this.value = '';
                updateSkillAnalysis();
            }
        });
        
        // Load existing skills from localStorage
        loadUserSkills();
    }
}

function addSkill() {
    const skillInput = document.getElementById('skillInput');
    const skill = skillInput.value.trim();
    
    if (skill && !skillExists(skill)) {
        addSkillToContainer(skill);
        skillInput.value = '';
        updateSkillAnalysis();
    }
}

function skillExists(skill) {
    const skills = Array.from(document.querySelectorAll('.skill-tag')).map(tag => 
        tag.textContent.replace('×', '').trim().toLowerCase()
    );
    return skills.includes(skill.toLowerCase());
}

function addSkillToContainer(skill) {
    const skillsContainer = document.getElementById('skillsContainer');
    
    const skillTag = document.createElement('div');
    skillTag.className = 'skill-tag';
    skillTag.innerHTML = `
        ${skill}
        <span class="remove-skill"><i class="fas fa-times"></i></span>
    `;
    
    // Add remove functionality
    skillTag.querySelector('.remove-skill').addEventListener('click', function() {
        this.parentElement.remove();
        updateSkillAnalysis();
    });
    
    skillsContainer.appendChild(skillTag);
    
    // Save to localStorage
    saveUserSkills();
}

function saveUserSkills() {
    const skills = Array.from(document.querySelectorAll('.skill-tag')).map(tag => 
        tag.textContent.replace('×', '').trim()
    );
    localStorage.setItem('userSkills', JSON.stringify(skills));
}

function loadUserSkills() {
    const skills = JSON.parse(localStorage.getItem('userSkills') || '[]');
    skills.forEach(skill => {
        if (!skillExists(skill)) {
            addSkillToContainer(skill);
        }
    });
    updateSkillAnalysis();
}

function updateSkillAnalysis() {
    const analysisContainer = document.getElementById('skillAnalysis');
    if (!analysisContainer) return;
    
    const skills = Array.from(document.querySelectorAll('.skill-tag')).map(tag => 
        tag.textContent.replace('×', '').trim()
    );
    
    if (skills.length === 0) {
        analysisContainer.innerHTML = `
            <h4><i class="fas fa-lightbulb"></i> Skill Analysis</h4>
            <p>Add some skills to get AI-powered analysis and improvement suggestions.</p>
        `;
        return;
    }
    
    // Categorize skills
    const techSkills = skills.filter(skill => 
        ['python', 'java', 'javascript', 'react', 'node', 'html', 'css', 'sql', 'mongodb', 'aws', 'docker', 'git']
        .some(tech => skill.toLowerCase().includes(tech))
    );
    
    const softSkills = skills.filter(skill => 
        ['communication', 'leadership', 'teamwork', 'problem', 'creative', 'time', 'adapt', 'critical']
        .some(soft => skill.toLowerCase().includes(soft))
    );
    
    const aiMlSkills = skills.filter(skill => 
        ['machine learning', 'ai', 'deep learning', 'nlp', 'tensorflow', 'pytorch', 'data science']
        .some(ai => skill.toLowerCase().includes(ai))
    );
    
    let analysisHTML = `
        <h4><i class="fas fa-chart-line"></i> AI Skill Analysis</h4>
        <p><strong>Total Skills:</strong> ${skills.length} skills detected</p>
        <p><strong>Technical Skills:</strong> ${techSkills.length} found (${Math.round(techSkills.length/skills.length*100)}% of total)</p>
        <p><strong>AI/ML Skills:</strong> ${aiMlSkills.length} found ${aiMlSkills.length > 0 ? '🎯' : '⚠️'}</p>
    `;
    
    // Add suggestions
    analysisHTML += `<p><strong>AI Suggestions:</strong></p><ul>`;
    
    if (techSkills.length < 3) {
        analysisHTML += `<li>Consider adding more technical skills (Python, JavaScript, etc.)</li>`;
    }
    
    if (aiMlSkills.length === 0) {
        analysisHTML += `<li>Add AI/ML skills to increase job match rate by 40%</li>`;
    }
    
    if (softSkills.length < 2) {
        analysisHTML += `<li>Include soft skills (Communication, Leadership) for better matches</li>`;
    }
    
    analysisHTML += `<li>Certifications in these skills can increase salary by 15-25%</li>`;
    analysisHTML += `</ul>`;
    
    analysisContainer.innerHTML = analysisHTML;
}

// ==================== FILE UPLOAD ====================
function initFileUpload() {
    const fileInput = document.getElementById('resumeFile');
    const uploadBox = document.getElementById('uploadBox');
    const fileInfo = document.getElementById('fileInfo');
    
    if (fileInput && uploadBox && fileInfo) {
        uploadBox.addEventListener('click', () => fileInput.click());
        
        fileInput.addEventListener('change', function(e) {
            if (this.files.length > 0) {
                const file = this.files[0];
                showFileInfo(file);
            }
        });
        
        // Drag and drop functionality
        uploadBox.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadBox.style.borderColor = '#4361ee';
            uploadBox.style.background = '#f0f4ff';
        });
        
        uploadBox.addEventListener('dragleave', () => {
            uploadBox.style.borderColor = '#ddd';
            uploadBox.style.background = '#f9f9f9';
        });
        
        uploadBox.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadBox.style.borderColor = '#ddd';
            uploadBox.style.background = '#f9f9f9';
            
            if (e.dataTransfer.files.length > 0) {
                const file = e.dataTransfer.files[0];
                if (isValidFileType(file)) {
                    showFileInfo(file);
                } else {
                    alert('Please upload a valid file type (PDF, DOC, DOCX, TXT, RTF)');
                }
            }
        });
    }
}

function isValidFileType(file) {
    const validTypes = ['application/pdf', 'application/msword', 
                       'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                       'text/plain', 'application/rtf'];
    return validTypes.includes(file.type);
}

function showFileInfo(file) {
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const fileSize = document.getElementById('fileSize');
    
    if (fileInfo && fileName && fileSize) {
        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);
        fileInfo.classList.add('show');
        
        // Auto-scroll to file info
        fileInfo.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function clearFile() {
    const fileInput = document.getElementById('resumeFile');
    const fileInfo = document.getElementById('fileInfo');
    const processingStatus = document.getElementById('processingStatus');
    
    if (fileInput) fileInput.value = '';
    if (fileInfo) fileInfo.classList.remove('show');
    if (processingStatus) {
        processingStatus.classList.remove('show');
        processingStatus.classList.remove('error');
    }
}

function analyzeResume() {
    const processingStatus = document.getElementById('processingStatus');
    const statusMessage = document.getElementById('statusMessage');
    const progressBar = document.getElementById('progressBar');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (!processingStatus || !statusMessage || !progressBar || !analyzeBtn) return;
    
    // Disable analyze button
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    
    // Show processing status
    processingStatus.classList.add('show');
    statusMessage.textContent = 'Processing your resume...';
    
    // Simulate processing
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 100) progress = 100;
        
        progressBar.style.width = progress + '%';
        
        if (progress < 30) {
            statusMessage.textContent = 'Uploading file...';
        } else if (progress < 60) {
            statusMessage.textContent = 'Extracting text with AI...';
        } else if (progress < 90) {
            statusMessage.textContent = 'Analyzing skills and experience...';
        } else {
            statusMessage.textContent = 'Finalizing analysis...';
        }
        
        if (progress >= 100) {
            clearInterval(interval);
            
            // Success - show results
            setTimeout(() => {
                statusMessage.textContent = '✅ Analysis complete! Resume parsed successfully.';
                analyzeBtn.innerHTML = '<i class="fas fa-robot"></i> View Analysis Results';
                analyzeBtn.disabled = false;
                
                // Redirect to resume builder with parsed data
                setTimeout(() => {
                    window.location.href = 'resume-builder.html?parsed=true';
                }, 1500);
            }, 500);
        }
    }, 200);
}

// ==================== JOB FILTERS ====================
function initJobFilters() {
    const jobSearch = document.getElementById('jobSearch');
    const filterExperience = document.getElementById('filterExperience');
    const filterLocation = document.getElementById('filterLocation');
    const sortJobs = document.getElementById('sortJobs');
    const filterBtn = document.getElementById('filterBtn');
    
    if (filterBtn) {
        filterBtn.addEventListener('click', filterJobs);
    }
    
    if (jobSearch) {
        jobSearch.addEventListener('input', debounce(filterJobs, 300));
    }
    
    if (filterExperience) {
        filterExperience.addEventListener('change', filterJobs);
    }
    
    if (filterLocation) {
        filterLocation.addEventListener('change', filterJobs);
    }
    
    if (sortJobs) {
        sortJobs.addEventListener('change', filterJobs);
    }
}

function filterJobs() {
    const search = document.getElementById('jobSearch')?.value.toLowerCase() || '';
    const experience = document.getElementById('filterExperience')?.value || '';
    const location = document.getElementById('filterLocation')?.value || '';
    const sort = document.getElementById('sortJobs')?.value || 'match';
    
    const jobsContainer = document.getElementById('jobsContainer');
    if (!jobsContainer) return;
    
    // Get all job cards
    const jobCards = Array.from(document.querySelectorAll('.job-card'));
    
    // Filter jobs
    jobCards.forEach(card => {
        const title = card.querySelector('.job-title')?.textContent.toLowerCase() || '';
        const company = card.querySelector('.job-company')?.textContent.toLowerCase() || '';
        const desc = card.querySelector('.job-description')?.textContent.toLowerCase() || '';
        const loc = card.querySelector('.job-location')?.textContent.toLowerCase() || '';
        const exp = card.getAttribute('data-experience') || '';
        
        let show = true;
        
        // Search filter
        if (search && !title.includes(search) && !company.includes(search) && !desc.includes(search)) {
            show = false;
        }
        
        // Experience filter
        if (experience && exp !== experience) {
            show = false;
        }
        
        // Location filter
        if (location && !loc.includes(location.toLowerCase())) {
            show = false;
        }
        
        card.style.display = show ? 'block' : 'none';
    });
    
    // Sort jobs
    const visibleCards = jobCards.filter(card => card.style.display !== 'none');
    visibleCards.sort((a, b) => {
        if (sort === 'salary') {
            const salaryA = parseFloat(a.getAttribute('data-salary') || 0);
            const salaryB = parseFloat(b.getAttribute('data-salary') || 0);
            return salaryB - salaryA;
        } else {
            const matchA = parseFloat(a.getAttribute('data-match') || 0);
            const matchB = parseFloat(b.getAttribute('data-match') || 0);
            return matchB - matchA;
        }
    });
    
    // Reorder in container
    visibleCards.forEach(card => {
        jobsContainer.appendChild(card);
    });
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ==================== FORM VALIDATION ====================
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = 'var(--danger-color)';
            input.focus();
            isValid = false;
        } else {
            input.style.borderColor = '';
        }
    });
    
    return isValid;
}

// ==================== DASHBOARD FUNCTIONS ====================
function loadDashboardData() {
    const userData = getUserData();
    
    // Update welcome message
    const welcomeElement = document.getElementById('dashboardWelcome');
    const subtitleElement = document.getElementById('dashboardSubtitle');
    
    if (welcomeElement && userData.name) {
        const isNewUser = localStorage.getItem('newUserFlag') === 'true';
        welcomeElement.textContent = isNewUser 
            ? `Welcome, ${userData.name}! 🎉` 
            : `Welcome Back, ${userData.name}! 👋`;
        
        // Clear the flag after showing welcome message
        if (isNewUser) {
            localStorage.removeItem('newUserFlag');
        }
    }
    
    if (subtitleElement) {
        subtitleElement.textContent = userData.isDemoUser
            ? 'Demo Account - Create your own account to save progress'
            : 'Your personalized dashboard and analytics';
    }
    
    // Show appropriate alerts
    const newUserAlert = document.getElementById('newUserAlert');
    const demoUserAlert = document.getElementById('demoUserAlert');
    
    if (newUserAlert && localStorage.getItem('newUserFlag') === 'true') {
        newUserAlert.style.display = 'flex';
    }
    
    if (demoUserAlert && userData.isDemoUser) {
        demoUserAlert.style.display = 'flex';
    }
    
    // Load resume data if exists
    loadUserResumeData();
}

function loadUserResumeData() {
    const userData = getUserData();
    const resumeData = JSON.parse(localStorage.getItem(`resume_${userData.email}`) || '{}');
    
    if (Object.keys(resumeData).length > 0) {
        // Update resume status
        const resumeStatusContent = document.getElementById('resumeStatusContent');
        if (resumeStatusContent) {
            resumeStatusContent.innerHTML = `
                <div style="margin: 25px 0;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                        <span style="font-weight: 600;">Completion</span>
                        <span style="font-weight: 700; color: var(--primary-color);">${resumeData.completion || 95}%</span>
                    </div>
                    <div style="background-color: var(--light-gray); height: 12px; border-radius: 6px;">
                        <div style="width: ${resumeData.completion || 95}%; height: 100%; background: var(--gradient-primary); border-radius: 6px;"></div>
                    </div>
                </div>
                
                <div style="margin-top: 30px;">
                    <h4 style="color: var(--dark-color); margin-bottom: 15px;">Resume Score: <span style="color: var(--primary-color);">${resumeData.score || '85'}/100</span></h4>
                    <p style="margin-top: 12px; color: var(--gray-color); display: flex; align-items: center; gap: 8px;">
                        <i class="fas fa-check-circle" style="color: var(--success-color);"></i> Your resume is well-optimized for ATS systems.
                    </p>
                    <p style="margin-top: 8px; color: var(--gray-color); display: flex; align-items: center; gap: 8px;">
                        <i class="fas fa-lightbulb" style="color: var(--warning-color);"></i> ${resumeData.suggestion || 'Consider adding more quantifiable achievements.'}
                    </p>
                </div>
                
                <div style="margin-top: 30px; display: flex; gap: 15px; flex-wrap: wrap;">
                    <a href="resume-builder.html" class="btn-primary">
                        <i class="fas fa-edit"></i> Edit Resume
                    </a>
                    <button class="btn-secondary" onclick="downloadResume()">
                        <i class="fas fa-download"></i> Download PDF
                    </button>
                    <button class="btn-success" onclick="getJobRecommendations()">
                        <i class="fas fa-briefcase"></i> Find Jobs
                    </button>
                </div>
            `;
        }
        
        // Update stats
        updateStat('resumeCompletion', `${resumeData.completion || 95}%`);
        updateStat('jobsMatched', resumeData.jobsMatched || '24');
        updateStat('applicationsSent', resumeData.applicationsSent || '8');
        updateStat('upcomingInterviews', resumeData.interviews || '3');
    }
}

function updateStat(elementId, value) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = value;
    }
}

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', function() {
    // Initialize shared functionality
    updateNavbarForAllPages();
    initMobileMenu();
    
    // Add logout functionality
    const logoutBtn = document.getElementById('logoutBtnNav');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logoutUser);
    }
    
    // Initialize page-specific features
    const currentPage = window.location.pathname.split('/').pop();
    
    switch(currentPage) {
        case 'resume-builder.html':
            initSkillsManagement();
            break;
        case 'upload-resume.html':
            initFileUpload();
            break;
        case 'jobs.html':
            initJobFilters();
            break;
        case 'dashboard.html':
            loadDashboardData();
            break;
        case 'login.html':
            // Login page specific init
            break;
    }
    
    // Add active class to current nav link
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-links a').forEach(link => {
        if (link.getAttribute('href') === currentPath.split('/').pop()) {
            link.classList.add('active');
        }
    });
});

// ==================== GLOBAL FUNCTIONS ====================
window.logoutUser = logoutUser;
window.clearFile = clearFile;
window.analyzeResume = analyzeResume;
window.filterJobs = filterJobs;