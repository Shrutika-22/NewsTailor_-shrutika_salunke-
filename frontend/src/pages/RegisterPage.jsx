import React from 'react';
import { Link } from 'react-router-dom';
import RegisterForm from '../components/auth/RegisterForm';

export default function RegisterPage() {
  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-14 h-14 mx-auto rounded-2xl gradient-bg flex items-center justify-center shadow-xl shadow-primary-500/20 mb-4">
            <span className="text-white font-bold text-xl">NT</span>
          </div>
          <h1 className="text-2xl font-display font-bold text-dark-100 mb-2">
            Create Your Account
          </h1>
          <p className="text-dark-400 text-sm">
            Join NewsTailor for personalized, bias-aware news
          </p>
        </div>

        <div className="glass-card p-8">
          <RegisterForm />
        </div>

        <p className="text-center text-sm text-dark-400 mt-6">
          Already have an account?{' '}
          <Link to="/login" className="text-primary-400 hover:text-primary-300 font-medium transition-colors">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
