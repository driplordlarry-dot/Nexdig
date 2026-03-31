// Authentication utilities with proper backend integration

const Auth = {
    // Get current user from session
    async getCurrentUser() {
        try {
            const response = await fetch('/api/auth/profile', {
                credentials: 'include'
            });
            if (response.ok) {
                return await response.json();
            }
            return null;
        } catch (error) {
            console.error('Error getting user:', error);
            return null;
        }
    },
    
    // Check if user is authenticated
    async isAuthenticated() {
        try {
            const response = await fetch('/api/auth/check-session', {
                credentials: 'include'
            });
            if (response.ok) {
                const data = await response.json();
                return data.authenticated;
            }
            return false;
        } catch (error) {
            console.error('Auth check failed:', error);
            return false;
        }
    },
    
    // Check if user is admin
    async isAdmin() {
        const user = await this.getCurrentUser();
        return user && ['super_admin','admin','org_admin'].includes(user.role);
    },
    
    // Login user
    async login(email, password) {
        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password }),
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // Store user info in localStorage for quick access
                localStorage.setItem('user', JSON.stringify(data.user));
                return { success: true, user: data.user };
            } else {
                return { success: false, error: data.error };
            }
        } catch (error) {
            console.error('Login error:', error);
            return { success: false, error: 'Network error' };
        }
    },
    
    // Register user
    async register(userData) {
        try {
            const response = await fetch('/api/auth/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(userData),
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                localStorage.setItem('user', JSON.stringify(data.user));
                return { success: true, user: data.user };
            } else {
                return { success: false, error: data.error };
            }
        } catch (error) {
            console.error('Registration error:', error);
            return { success: false, error: 'Network error' };
        }
    },
    
    // Logout user
    async logout() {
        try {
            await fetch('/api/auth/logout', {
                method: 'POST',
                credentials: 'include'
            });
            
            // Clear localStorage
            localStorage.removeItem('user');
            
            // Redirect to login page
            window.location.href = '/login';
        } catch (error) {
            console.error('Logout error:', error);
        }
    },
    
    // Update user profile
    async updateProfile(profileData) {
        try {
            const response = await fetch('/api/auth/profile', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(profileData),
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // Update localStorage
                const user = JSON.parse(localStorage.getItem('user') || '{}');
                Object.assign(user, profileData);
                localStorage.setItem('user', JSON.stringify(user));
                return { success: true };
            } else {
                return { success: false, error: data.error };
            }
        } catch (error) {
            console.error('Profile update error:', error);
            return { success: false, error: 'Network error' };
        }
    },
    
    // Change password
    async changePassword(currentPassword, newPassword) {
        try {
            const response = await fetch('/api/auth/change-password', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword
                }),
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                return { success: true };
            } else {
                return { success: false, error: data.error };
            }
        } catch (error) {
            console.error('Password change error:', error);
            return { success: false, error: 'Network error' };
        }
    },
    
    // Protected fetch with auto auth handling
    async protectedFetch(url, options = {}) {
        options.credentials = 'include';
        
        let response = await fetch(url, options);
        
        // If unauthorized, try to refresh token
        if (response.status === 401) {
            try {
                const refreshResponse = await fetch('/api/auth/refresh', {
                    method: 'POST',
                    credentials: 'include'
                });
                
                if (refreshResponse.ok) {
                    // Retry original request
                    response = await fetch(url, options);
                } else {
                    // Refresh failed, redirect to login
                    this.logout();
                    return response;
                }
            } catch (error) {
                console.error('Token refresh failed:', error);
                this.logout();
            }
        }
        
        return response;
    },
    
    // Validate email
    validateEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },
    
    // Validate password
    validatePassword(password) {
        const errors = [];
        
        if (password.length < 8) {
            errors.push('Password must be at least 8 characters long');
        }
        if (!/\d/.test(password)) {
            errors.push('Password must contain at least one number');
        }
        if (!/[A-Z]/.test(password)) {
            errors.push('Password must contain at least one uppercase letter');
        }
        if (!/[a-z]/.test(password)) {
            errors.push('Password must contain at least one lowercase letter');
        }
        
        return {
            isValid: errors.length === 0,
            errors
        };
    },
    
    // Get stored user (from localStorage)
    getStoredUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    },
    
    // Check if user is logged in (quick check)
    isLoggedIn() {
        return !!this.getStoredUser();
    },

    getAccessToken() {
        return localStorage.getItem('access_token');
    }
};

// Password visibility toggle
function setupPasswordToggles() {
    document.querySelectorAll('.password-toggle').forEach(toggle => {
        if (toggle.dataset.bound === 'true') {
            return;
        }
        toggle.dataset.bound = 'true';
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            const input = this.closest('.password-input').querySelector('input');
            if (!input) return;
            const type = input.getAttribute('type') === 'password' ? 'text' : 'password';
            input.setAttribute('type', type);
            this.innerHTML = type === 'password' ? 
                '<i class="fas fa-eye"></i>' : 
                '<i class="fas fa-eye-slash"></i>';
        });
    });
}

// Form validation helper
function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        const errorElement = input.parentElement.querySelector('.error-message');
        if (errorElement) {
            errorElement.textContent = '';
            
            if (!input.value.trim()) {
                errorElement.textContent = 'This field is required';
                isValid = false;
            } else if (input.type === 'email' && !Auth.validateEmail(input.value)) {
                errorElement.textContent = 'Please enter a valid email address';
                isValid = false;
            }
        }
    });
    
    return isValid;
}

// Auto-check authentication on protected pages
async function checkAuthOnLoad() {
    const protectedPages = ['/dashboard', '/documents', '/workflows', '/profile'];
    const currentPath = window.location.pathname;
    
    const isProtected = protectedPages.some(page => currentPath === page || currentPath.startsWith(page + '/'));
    
    if (isProtected) {
        const isAuth = await Auth.isAuthenticated();
        if (!isAuth) {
            window.location.href = '/login';
        }
    }
}

// Initialize auth features on page load
document.addEventListener('DOMContentLoaded', function() {
    setupPasswordToggles();
    
    // Check authentication for protected pages
    checkAuthOnLoad().catch(console.error);
    
    // Auto-logout after 30 minutes of inactivity (optional)
    setupAutoLogout(30);
});

// Auto-logout after inactivity
function setupAutoLogout(timeoutMinutes = 30) {
    let timeout;
    
    function resetTimer() {
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            if (Auth.isLoggedIn()) {
                Auth.logout();
            }
        }, timeoutMinutes * 60 * 1000);
    }
    
    // Reset timer on user activity
    ['mousemove', 'keypress', 'scroll', 'click'].forEach(event => {
        document.addEventListener(event, resetTimer);
    });
    
    resetTimer();
}

// Make Auth available globally
window.Auth = Auth;
window.setupPasswordToggles = setupPasswordToggles;
