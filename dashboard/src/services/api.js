/**
 * FraudShield AI — API Service
 * Centralized API communication layer.
 */

const API_BASE = '/api';

class ApiService {
  constructor(baseUrl = API_BASE) {
    this.baseUrl = baseUrl;
    this.token = localStorage.getItem('fraudshield_token');
    this.offline = false;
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
      this.offline = false;
      updateOfflineBadge(this.offline);
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        const error = new Error(formatDetail(body.detail) || `HTTP ${response.status}`);
        error.status = response.status;
        error.detail = body.detail;
        throw error;
      }
      const result = await response.json();
      return result;
    } catch (error) {
      if (error instanceof TypeError || error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        this.offline = true;
        updateOfflineBadge(this.offline);
        return null;
      }
      throw error;
    }
  }

  // --- Scan endpoints ---
  async scanText(text) {
    return this.request('/scan/text', {
      method: 'POST',
      body: JSON.stringify({ text }),
    });
  }

  async scanURL(url) {
    return this.request('/scan/url', {
      method: 'POST',
      body: JSON.stringify({ url }),
    });
  }

  async scanUPI(data) {
    return this.request('/scan/upi', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async lookupNumber(phoneNumber) {
    return this.request('/scan/number', {
      method: 'POST',
      body: JSON.stringify({ phone_number: phoneNumber }),
    });
  }

  // --- Community endpoints ---
  async submitReport(data) {
    return this.request('/community/report', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getTrending() {
    return this.request('/community/trending');
  }

  async getHeatmap() {
    return this.request('/community/heatmap');
  }

  // --- Dashboard endpoints ---
  async getDashboardStats() {
    return this.request('/dashboard/stats');
  }

  async getRecentActivity() {
    return this.request('/dashboard/recent');
  }
}

export const api = new ApiService();

export function getApiErrorMessage(error) {
  if (error?.status && error.detail) return formatDetail(error.detail);
  return 'Could not reach the scanner';
}

function formatDetail(detail) {
  if (Array.isArray(detail)) {
    return detail.map(item => typeof item === 'string' ? item : item.msg || JSON.stringify(item)).join('; ');
  }
  return detail ? String(detail) : '';
}

function updateOfflineBadge(isOffline) {
  const badge = document.getElementById('offline-badge');
  if (badge) badge.hidden = !isOffline;
}
