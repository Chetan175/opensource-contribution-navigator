import axios from 'axios';

// Backend base URL
const API_URL = 'http://127.0.0.1:8080/api';

// Create user profile
export const createProfile = async (profileData) => {
    const res = await axios.post(`${API_URL}/profile`, profileData);
    return res.data;
};

// Analyze repository
export const analyzeRepository = async (repoUrl) => {
    const res = await axios.post(`${API_URL}/repositories/analyze`, { repository_url: repoUrl });
    return res.data;
};

// Get recommendations
export const getRecommendations = async (repoName, profileId) => {
    const res = await axios.post(`${API_URL}/recommendations`, { repository: repoName, profile_id: profileId });
    return res.data;
};
