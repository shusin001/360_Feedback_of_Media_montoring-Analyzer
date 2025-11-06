// ArticleList.jsx
import React from 'react';

const ArticleList = ({ articles, addArticle, userId }) => (
  <div className="w-full max-w-4xl flex flex-col items-center space-y-6">
    <div className="w-full bg-gray-800 p-4 rounded-xl shadow-lg flex flex-col sm:flex-row justify-between items-center space-y-4 sm:space-y-0">
      <div className="flex-1 text-sm text-gray-300">
        User ID: <span className="font-mono text-xs">{userId}</span>
      </div>
      <button
        onClick={addArticle}
        className="px-4 py-2 bg-green-600 hover:bg-green-700 transition-all text-white rounded-lg shadow-md active:scale-95 duration-200"
      >
        Add Sample Article
      </button>
    </div>
    
    <div className="w-full space-y-4">
      {articles.length > 0 ? (
        articles.map((article) => (
          <div key={article._id} className="w-full bg-gray-800 p-6 rounded-xl shadow-lg border-l-4" style={{ borderColor: article.tonality === 'negative' ? '#ef4444' : article.tonality === 'positive' ? '#22c55e' : '#6b7280' }}>
            <h2 className="text-xl font-semibold mb-2">{article.title}</h2>
            <p className="text-gray-300 text-sm italic mb-4">
              {new Date(article.timestamp).toLocaleString()}
            </p>
            <p className="text-gray-400 mb-4">{article.text_snippet}</p>
            <div className="flex flex-wrap gap-2 text-sm">
              {article.department_tags.map(tag => (
                <span key={tag} className="bg-gray-700 text-gray-200 px-3 py-1 rounded-full font-medium">
                  {tag}
                </span>
              ))}
              <span className={`px-3 py-1 rounded-full font-bold capitalize ${article.tonality === 'negative' ? 'bg-red-500' : article.tonality === 'positive' ? 'bg-green-500' : 'bg-gray-500'}`}>
                {article.tonality}
              </span>
            </div>
          </div>
        ))
      ) : (
        <div className="bg-gray-800 p-6 rounded-xl text-center text-gray-400">
          No articles found. Click "Add Sample Article" to get started.
        </div>
      )}
    </div>
  </div>
);

export default ArticleList;
