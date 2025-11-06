// App.jsx
import React, { useState, useEffect } from 'react';
import ArticleList from './components/ArticleList';
import Auth from './components/Auth';
import { fetchArticles, addSampleArticle } from './services/api';

const App = () => {
  const [userId, setUserId] = useState(null);
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(false);

  // Load articles when the user is signed in
  const loadArticles = async (id) => {
    setLoading(true);
    const fetchedArticles = await fetchArticles(id);
    setArticles(fetchedArticles);
    setLoading(false);
  };

  useEffect(() => {
    if (userId) {
      loadArticles(userId);
    }
  }, [userId]);

  const handleAddArticle = async () => {
    await addSampleArticle(userId);
    // Reload articles after adding a new one
    await loadArticles(userId);
  };

  const handleSignIn = (id) => {
    setUserId(id);
  };

  const handleSignOut = () => {
    setUserId(null);
    setArticles([]);
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white font-sans flex flex-col items-center p-4">
      <header className="w-full max-w-4xl text-center py-8">
        <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-teal-500">
          News Crawler & Sentiment Analysis
        </h1>
        <p className="text-gray-400 mt-2">Powered by React & MongoDB Atlas</p>
      </header>

      {userId ? (
        <>
          <div className="w-full max-w-4xl flex justify-end mb-4">
            <button
              onClick={handleSignOut}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 transition-all text-white rounded-lg shadow-md active:scale-95 duration-200"
            >
              Sign Out
            </button>
          </div>
          {loading ? (
            <div className="text-xl animate-pulse text-gray-400">Loading Articles...</div>
          ) : (
            <ArticleList
              articles={articles}
              addArticle={handleAddArticle}
              userId={userId}
            />
          )}
        </>
      ) : (
        <Auth onSignIn={handleSignIn} />
      )}
    </div>
  );
};

export default App;
