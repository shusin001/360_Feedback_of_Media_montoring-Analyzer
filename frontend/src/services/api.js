// api.js
const API_BASE_URL = '/api';

export const fetchArticles = async (userId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/articles?userId=${userId}`);
    if (!response.ok) throw new Error(`HTTP error! Status: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error("Error fetching articles:", error);
    return [];
  }
};

export const addSampleArticle = async (userId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/articles`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ userId }),
    });
    if (!response.ok) throw new Error(`HTTP error! Status: ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error("Error adding article:", error);
  }
};
