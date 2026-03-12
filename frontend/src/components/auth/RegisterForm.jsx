import React, { useState, useEffect } from 'react';
import useAuth from '../../hooks/useAuth';

export default function RegisterForm() {
  const { register, loading, error, clearError } = useAuth();
  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [validationError, setValidationError] = useState('');

  useEffect(() => {
    return () => clearError();
  }, [clearError]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setValidationError('');
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setValidationError('');

    if (!form.username || !form.email || !form.password || !form.confirmPassword) {
      setValidationError('All fields are required.');
      return;
    }

    if (form.username.length < 3) {
      setValidationError('Username must be at least 3 characters.');
      return;
    }

    if (form.password.length < 6) {
      setValidationError('Password must be at least 6 characters.');
      return;
    }

    if (form.password !== form.confirmPassword) {
      setValidationError('Passwords do not match.');
      return;
    }

    register(form.username, form.email, form.password);
  };

  const displayError = validationError || error;

  return (
    <form onSubmit={handleSubmit} className="space-y-5" id="register-form">
      {displayError && (
        <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm animate-fade-in">
          {displayError}
        </div>
      )}

      <div className="space-y-2">
        <label htmlFor="register-username" className="block text-sm font-medium text-dark-300">
          Username
        </label>
        <input
          id="register-username"
          name="username"
          type="text"
          value={form.username}
          onChange={handleChange}
          placeholder="johndoe"
          className="input-field"
          required
          autoComplete="username"
          minLength={3}
        />
      </div>

      <div className="space-y-2">
        <label htmlFor="register-email" className="block text-sm font-medium text-dark-300">
          Email Address
        </label>
        <input
          id="register-email"
          name="email"
          type="email"
          value={form.email}
          onChange={handleChange}
          placeholder="you@example.com"
          className="input-field"
          required
          autoComplete="email"
        />
      </div>

      <div className="space-y-2">
        <label htmlFor="register-password" className="block text-sm font-medium text-dark-300">
          Password
        </label>
        <input
          id="register-password"
          name="password"
          type="password"
          value={form.password}
          onChange={handleChange}
          placeholder="••••••••"
          className="input-field"
          required
          autoComplete="new-password"
          minLength={6}
        />
      </div>

      <div className="space-y-2">
        <label htmlFor="register-confirm" className="block text-sm font-medium text-dark-300">
          Confirm Password
        </label>
        <input
          id="register-confirm"
          name="confirmPassword"
          type="password"
          value={form.confirmPassword}
          onChange={handleChange}
          placeholder="••••••••"
          className="input-field"
          required
          autoComplete="new-password"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="btn-primary w-full flex items-center justify-center gap-2"
        id="register-submit"
      >
        {loading ? (
          <>
            <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            Creating account...
          </>
        ) : (
          'Create Account'
        )}
      </button>
    </form>
  );
}
