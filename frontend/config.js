// =====================================================
// CONFIG — Change this to your Render backend URL
// =====================================================
const API_BASE = "https://unique-image-blockchain.onrender.com";

// Helper to make API calls
async function apiCall(endpoint, options = {}) {
    const res = await fetch(`${API_BASE}${endpoint}`, {
        credentials: 'include',
        ...options,
    });
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
}
