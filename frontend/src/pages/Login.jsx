import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Lock, Building, Mail, Globe } from 'lucide-react';

const Login = () => {
    const navigate = useNavigate();
    const [isLogin, setIsLogin] = useState(false);
    const [formData, setFormData] = useState({
        company: '',
        email: '',
        password: '',
        website: ''
    });
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleInputChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setIsSubmitting(true);

        // Timeout Controller to prevent infinite loading
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 10000); // 10s timeout

        try {
            // --- LOGIN FLOW ---
            if (isLogin) {
                // Changed localhost to 127.0.0.1 to avoid Windows IPv6 resolution issues
                const response = await fetch('http://127.0.0.1:8000/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        email: formData.email,
                        password: formData.password
                    }),
                    signal: controller.signal
                });
                clearTimeout(timeoutId);

                if (!response.ok) {
                    const error = await response.json().catch(() => ({}));
                    throw new Error(error.detail || 'Login failed');
                }

                const user = await response.json();

                // Store User Context
                localStorage.setItem("userCompany", JSON.stringify({
                    name: user.company_name,
                    email: user.email,
                    website: user.website,
                    leadId: user.id
                }));

                navigate('/dashboard');
                return;
            }

            // --- REGISTRATION FLOW ---
            // Changed localhost to 127.0.0.1 to avoid Windows IPv6 resolution issues
            const response = await fetch('http://127.0.0.1:8000/api/auth/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: formData.email,
                    password: formData.password,
                    company_name: formData.company,
                    website: formData.website
                }),
                signal: controller.signal
            });
            clearTimeout(timeoutId);

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const msg = typeof errorData.detail === 'object' ? JSON.stringify(errorData.detail) : (errorData.detail || 'Registration failed');
                throw new Error(msg);
            }

            // Success -> Prompt to Login
            alert("✅ Account created! Please log in with your credentials.");
            setIsLogin(true);
            setFormData(prev => ({ ...prev, password: '' }));

        } catch (error) {
            console.error('Error:', error);
            if (error.name === 'AbortError') {
                alert("Server Timeout: The backend is hanging. This usually means the Database Connection is blocked or misconfigured. Please check your backend terminal.");
            } else if (error.message === 'Failed to fetch') {
                alert("Connection Error: Cannot reach the Backend Server at http://127.0.0.1:8000.\n\nPlease ensure:\n1. The Backend is running (check terminal)\n2. The Database is running (Docker)");
            } else {
                alert(`Action Failed: ${error.message}`);
            }
        } finally {
            clearTimeout(timeoutId);
            setIsSubmitting(false);
        }
    };

    return (
        <div className="min-h-screen bg-black flex items-center justify-center p-4 font-sans relative overflow-hidden text-white">
            {/* Background Gradients */}
            <div className="absolute top-0 left-0 w-full h-full overflow-hidden z-0 pointer-events-none">
                <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-purple-500/10 rounded-full blur-[120px]" />
                <div className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] bg-blue-500/10 rounded-full blur-[120px]" />
            </div>

            <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="max-w-md w-full bg-zinc-900/80 border border-zinc-800 rounded-3xl p-8 backdrop-blur-xl relative z-10 shadow-2xl"
            >
                <div className="text-center mb-8">
                    <h1 className="text-3xl font-bold mb-2">
                        {isLogin ? 'Welcome Back' : 'Get Started'}
                    </h1>
                    <p className="text-zinc-500 text-sm">
                        {isLogin ? 'Enter your credentials to access the dashboard.' : 'Setup your company account for AI processing.'}
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4">

                    {/* COMPANY INPUT - Only for Sign Up */}
                    {!isLogin && (
                        <div className="space-y-1">
                            <label className="text-xs font-bold text-zinc-500 uppercase ml-1">Company Name</label>
                            <div className="relative">
                                <Building className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
                                <input
                                    type="text"
                                    name="company"
                                    required={!isLogin}
                                    value={formData.company}
                                    onChange={handleInputChange}
                                    placeholder="Acme Inc."
                                    className="w-full bg-zinc-950 border border-zinc-800 focus:border-green-500 focus:ring-1 focus:ring-green-500 rounded-xl py-3 pl-10 pr-4 text-white placeholder-zinc-600 outline-none transition-all"
                                />
                            </div>
                        </div>
                    )}

                    <div className="space-y-1">
                        <label className="text-xs font-bold text-zinc-500 uppercase ml-1">Company Email</label>
                        <div className="relative">
                            <Mail className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
                            <input
                                type="email"
                                name="email"
                                required
                                value={formData.email}
                                onChange={handleInputChange}
                                placeholder="you@company.com"
                                className="w-full bg-zinc-950 border border-zinc-800 focus:border-green-500 focus:ring-1 focus:ring-green-500 rounded-xl py-3 pl-10 pr-4 text-white placeholder-zinc-600 outline-none transition-all"
                            />
                        </div>
                    </div>

                    <div className="space-y-1">
                        <label className="text-xs font-bold text-zinc-500 uppercase ml-1">Password</label>
                        <div className="relative">
                            <Lock className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
                            <input
                                type="password"
                                name="password"
                                required
                                value={formData.password}
                                onChange={handleInputChange}
                                placeholder="••••••••"
                                className="w-full bg-zinc-950 border border-zinc-800 focus:border-green-500 focus:ring-1 focus:ring-green-500 rounded-xl py-3 pl-10 pr-4 text-white placeholder-zinc-600 outline-none transition-all"
                            />
                        </div>
                    </div>

                    {/* WEBSITE INPUT - Only for Sign Up */}
                    {!isLogin && (
                        <div className="space-y-1">
                            <label className="text-xs font-bold text-zinc-500 uppercase ml-1">Company Website</label>
                            <div className="relative">
                                <Globe className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
                                <input
                                    type="text"
                                    name="website"
                                    required={!isLogin}
                                    value={formData.website}
                                    onChange={handleInputChange}
                                    placeholder="www.company.com"
                                    className="w-full bg-zinc-950 border border-zinc-800 focus:border-green-500 focus:ring-1 focus:ring-green-500 rounded-xl py-3 pl-10 pr-4 text-white placeholder-zinc-600 outline-none transition-all"
                                />
                            </div>
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={isSubmitting}
                        className="w-full bg-white text-black hover:bg-gray-200 py-3 rounded-xl font-bold transition-all mt-6 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                    >
                        {isSubmitting ? (
                            <>
                                <div className="w-5 h-5 border-2 border-zinc-400 border-t-black rounded-full animate-spin" />
                                {isLogin ? "Logging In..." : "Creating Account..."}
                            </>
                        ) : (
                            isLogin ? "Log In" : "Create Account"
                        )}
                    </button>

                    <div className="pt-4 text-center">
                        <button
                            type="button"
                            onClick={() => setIsLogin(!isLogin)}
                            className="text-zinc-500 hover:text-white text-sm transition-colors"
                        >
                            {isLogin ? (
                                <>Don't have an account? <span className="text-green-400 font-bold">Sign Up</span></>
                            ) : (
                                <>Already have an account? <span className="text-green-400 font-bold">Log In</span></>
                            )}
                        </button>
                    </div>
                </form>
            </motion.div>
        </div>
    );
};

export default Login;
