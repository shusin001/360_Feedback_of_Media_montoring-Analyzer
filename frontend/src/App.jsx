import React, { useState, useEffect } from 'react';
import Auth from './components/Auth';
import ArticleList from './components/ArticleList';
import api from './services/api';

const App = () => {
    const [userId, setUserId] = useState(localStorage.getItem('userId'));
    const [articles, setArticles] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);

    const fetchArticles = async (id) => {
        try {
            setIsLoading(true);
            const data = await api.getArticles(id);
            setArticles(data);
            setError(null);
        } catch (err) {
            setError(err.message);
            setArticles([]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleLogin = (id) => {
        setUserId(id);
        localStorage.setItem('userId', id);
        fetchArticles(id);
    };

    const handleLogout = () => {
        setUserId(null);
        localStorage.removeItem('userId');
        setArticles([]);
    };

    const handleCrawlNews = async () => {
        try {
            setIsLoading(true);
            const response = await api.crawlNews(userId);
            if (response.message) {
                // Wait for the backend to process and save the articles
                setTimeout(() => fetchArticles(userId), 2000);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        if (userId) {
            fetchArticles(userId);
        }
    }, [userId]);

    return (
        <div className="min-h-screen bg-gray-100 dark:bg-gray-900 text-gray-900 dark:text-gray-100 flex flex-col items-center p-4 transition-colors duration-300">
            <header className="w-full max-w-4xl text-center py-6">
                <h1 className="text-4xl font-extrabold tracking-tight md:text-5xl">
                    News Crawler & Sentiment Analysis
                </h1>
                <p className="mt-2 text-sm md:text-base text-gray-500 dark:text-gray-400">
                    Powered by React & MongoDB Atlas
                </p>
            </header>

            {!userId ? (
                <div className="w-full max-w-md">
                    <Auth onLogin={handleLogin} />
                </div>
            ) : (
                <div className="w-full max-w-4xl">
                    <div className="flex justify-between items-center mb-6">
                        <span className="text-sm md:text-base font-medium">User ID: {userId}</span>
                        <div className="flex space-x-2">
                            <button
                                onClick={handleCrawlNews}
                                disabled={isLoading}
                                className="px-4 py-2 bg-green-500 text-white rounded-lg shadow-md hover:bg-green-600 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                            >
                                {isLoading ? 'Crawling...' : 'Crawl Live News'}
                            </button>
                            <button
                                onClick={handleLogout}
                                className="px-4 py-2 bg-red-500 text-white rounded-lg shadow-md hover:bg-red-600 transition-colors"
                            >
                                Sign Out
                            </button>
                        </div>
                    </div>
                    
                    {error && (
                        <div className="bg-red-500 text-white p-4 rounded-lg mb-6">
                            Error: {error}
                        </div>
                    )}

                    <ArticleList articles={articles} isLoading={isLoading} />
                </div>
            )}
        </div>
    );
};

export default App;
