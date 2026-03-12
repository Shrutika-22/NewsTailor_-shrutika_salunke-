import React from 'react';
import { Link } from 'react-router-dom';
import LoginForm from '../components/auth/LoginForm';

export default function LoginPage() {
  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-14 h-14 mx-auto rounded-2xl gradient-bg flex items-center justify-center shadow-xl shadow-primary-500/20 mb-4">
            <span className="text-white font-bold text-xl">NT</span>
          </div>
          <h1 className="text-2xl font-display font-bold text-dark-100 mb-2">
            Welcome Back
          </h1>
          <p className="text-dark-400 text-sm">
            Sign in to your personalized news feed
          </p>
        </div>

        <div className="glass-card p-8">
          <LoginForm />
        </div>

        <p className="text-center text-sm text-dark-400 mt-6">
          Don't have an account?{' '}
          <Link to="/register" className="text-primary-400 hover:text-primary-300 font-medium transition-colors">
            Create one
          </Link>
        </p>
      </div>
    </div>
  );
}
