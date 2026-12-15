/**
 * FraudShield AI — API Service
 * Centralized API communication layer.
 */

const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
  ? 'http://localhost:8080' 
  : `http://${window.location.hostname}:8080`;

class ApiService {
  constructor(baseUrl = API_BASE) {
    this.baseUrl = baseUrl;
    this.token = localStorage.getItem('fraudshield_token');
  }

  get headers() {
    const h = { 'Content-Type': 'application/json' };
    if (this.token) h['Authorization'] = `Bearer ${this.token}`;
    return h;
  }

  async request(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseUrl}${endpoint}`, {
        headers: this.headers,
        ...options,
      });
      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        console.warn(`API unavailable, using demo mode for: ${endpoint}`);
        return null;
      }
      throw error;
    }
  }

  // --- Scan endpoints ---
  async scanText(text) {
    return this.request('/api/scan/text', {
      method: 'POST',
      body: JSON.stringify({ text }),
    });
  }

  async scanURL(url) {
    return this.request('/api/scan/url', {
      method: 'POST',
      body: JSON.stringify({ url }),
    });
  }

  async scanUPI(data) {
    return this.request('/api/scan/upi', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async lookupNumber(phoneNumber) {
    return this.request('/api/scan/number', {
      method: 'POST',
      body: JSON.stringify({ phone_number: phoneNumber }),
    });
  }

  // --- Community endpoints ---
  async submitReport(data) {
    return this.request('/api/community/report', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getTrending() {
    return this.request('/api/community/trending');
  }

  async getHeatmap() {
    return this.request('/api/community/heatmap');
  }

  // --- Dashboard endpoints ---
  async getDashboardStats() {
    return this.request('/api/dashboard/stats');
  }

  async getRecentActivity() {
    return this.request('/api/dashboard/recent');
  }
}

export const api = new ApiService();
