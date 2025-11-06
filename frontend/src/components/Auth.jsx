// Auth.jsx
import React, { useState } from 'react';

const Auth = ({ onSignIn }) => {
  const [isLoginView, setIsLoginView] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const endpoint = isLoginView ? '/api/login' : '/api/signup';
    const body = JSON.stringify({ email, password });

    try {
      const response = await fetch(`http://127.0.0.1:5000${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: body,
      });

      const data = await response.json();

      if (response.ok) {
        // Successful login or signup
        onSignIn(data.userId);
      } else {
        // Handle API errors
        setError(data.error || 'Something went wrong. Please try again.');
      }
    } catch (err) {
      setError('Network error. Please check the backend server.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-md p-8 bg-gray-800 rounded-xl shadow-lg">
      <div className="flex justify-center mb-6">
        <button
          onClick={() => setIsLoginView(true)}
          className={`px-4 py-2 font-semibold text-lg ${isLoginView ? 'text-white border-b-2 border-blue-500' : 'text-gray-400'}`}
        >
          Login
        </button>
        <button
          onClick={() => setIsLoginView(false)}
          className={`px-4 py-2 font-semibold text-lg ${!isLoginView ? 'text-white border-b-2 border-blue-500' : 'text-gray-400'}`}
        >
          Sign Up
        </button>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <h2 className="text-2xl font-bold text-center text-white">{isLoginView ? 'Welcome Back!' : 'Create an Account'}</h2>
        
        {error && (
          <div className="bg-red-900 text-red-300 p-3 rounded-lg text-sm text-center">
            {error}
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Email Address</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-4 py-2 bg-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-4 py-2 bg-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full px-4 py-3 bg-blue-600 hover:bg-blue-700 transition-all text-white font-semibold rounded-lg shadow-md active:scale-95 duration-200 disabled:opacity-50"
        >
          {loading ? 'Processing...' : (isLoginView ? 'Log In' : 'Sign Up')}
        </button>
      </form>
    </div>
  );
};

export default Auth;
