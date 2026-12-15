/**
 * FraudShield AI — Main Application
 *
 * Entry point that initializes all components:
 * - Navigation (smooth scrolling, active state)
 * - Hero counter animation
 * - Scan Center (tabs, API calls, result rendering)
 * - Dashboard (stats, activity feed)
 * - India Fraud Map
 * - Community (trending, report form)
 */

import './style.css';
import { api } from './services/api.js';
import { demoData, exampleInputs } from './data/demo.js';
import {
  renderTextResult,
  renderURLResult,
  renderUPIResult,
  renderPhoneResult,
  renderLoading,
} from './components/results.js';
import { renderIndiaMap, renderStateDetail } from './components/india-map.js';
import { drawPieChart, drawTrendChart } from './components/charts.js';
import { liveCallScanner } from './components/live-call.js';

// =============================================
// NAVIGATION
// =============================================
function initNavigation() {
  const links = document.querySelectorAll('.nav__link');
  const toggle = document.getElementById('mobile-toggle');
  const navLinks = document.getElementById('nav-links');

  // Smooth scroll + active state
  links.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetId = link.getAttribute('href').slice(1);
      const target = document.getElementById(targetId);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
      links.forEach(l => l.classList.remove('active'));
      link.classList.add('active');
      navLinks.classList.remove('open');
    });
  });

  // Mobile toggle
  if (toggle) {
    toggle.addEventListener('click', () => {
      navLinks.classList.toggle('open');
    });
  }

  // Active state on scroll
  const sections = document.querySelectorAll('section[id]');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;
        links.forEach(l => {
          l.classList.toggle('active', l.dataset.section === id);
        });
      }
    });
  }, { threshold: 0.3 });

  sections.forEach(s => observer.observe(s));
}

// =============================================
// HERO COUNTER ANIMATION
// =============================================
function initHeroCounters() {
  const counters = document.querySelectorAll('.hero__stat-number');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounters(counters);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  const heroStats = document.getElementById('hero-stats');
  if (heroStats) observer.observe(heroStats);
}

function animateCounters(counters) {
  counters.forEach(counter => {
    const target = parseInt(counter.dataset.target, 10);
    const duration = 2000;
    const startTime = performance.now();

    function update(currentTime) {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      // Ease-out cubic
      const ease = 1 - Math.pow(1 - progress, 3);
      const current = Math.round(ease * target);
      counter.textContent = current.toLocaleString();

      if (progress < 1) {
        requestAnimationFrame(update);
      }
    }
    requestAnimationFrame(update);
  });
}

// =============================================
// SCAN CENTER
// =============================================
function initScanCenter() {
  // Tab switching
  const tabs = document.querySelectorAll('.scan-tab');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const tabId = tab.dataset.tab;
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');

      document.querySelectorAll('.scan-panel').forEach(p => p.classList.remove('active'));
      document.getElementById(`panel-${tabId}`).classList.add('active');

      // Stop live call recording/simulation if leaving the tab
      if (tabId !== 'livecall') {
        liveCallScanner.stopAll();
      }
    });
  });

  // Text scan
  document.getElementById('scan-text-btn')?.addEventListener('click', handleTextScan);
  document.getElementById('text-example-btn')?.addEventListener('click', () => {
    document.getElementById('text-input').value = exampleInputs.text;
  });

  // URL scan
  document.getElementById('scan-url-btn')?.addEventListener('click', handleURLScan);
  document.getElementById('url-example-btn')?.addEventListener('click', () => {
    document.getElementById('url-input').value = exampleInputs.url;
  });

  // UPI scan
  document.getElementById('scan-upi-btn')?.addEventListener('click', handleUPIScan);
  document.getElementById('upi-example-btn')?.addEventListener('click', () => {
    document.getElementById('upi-recipient').value = exampleInputs.upi.recipient_upi;
    document.getElementById('upi-amount').value = exampleInputs.upi.amount;
    document.getElementById('upi-context').value = exampleInputs.upi.context;
    document.getElementById('upi-new-recipient').checked = exampleInputs.upi.is_new_recipient;
  });

  // Phone lookup
  document.getElementById('scan-phone-btn')?.addEventListener('click', handlePhoneLookup);
  document.getElementById('phone-example-btn')?.addEventListener('click', () => {
    document.getElementById('phone-input').value = '+91-98765-43210';
  });
}

async function handleTextScan() {
  const text = document.getElementById('text-input')?.value?.trim();
  if (!text) return showToast('Please enter text to analyze', 'error');

  const resultEl = document.getElementById('text-result');
  resultEl.innerHTML = renderLoading('Analyzing text for scam patterns...');

  try {
    let result = await api.scanText(text);
    if (!result) {
      // Demo mode — determine if the text looks like a scam
      const scamKeywords = ['otp', 'kyc', 'arrest', 'block', 'police', 'cbi', 'urgent', 'parcel', 'aadhaar', 'refund', 'upi pin'];
      const isScammy = scamKeywords.some(k => text.toLowerCase().includes(k));
      result = isScammy ? demoData.textScan.scam : demoData.textScan.safe;
    }
    resultEl.innerHTML = renderTextResult(result);
  } catch (err) {
    resultEl.innerHTML = renderTextResult(demoData.textScan.scam);
  }
}

async function handleURLScan() {
  const url = document.getElementById('url-input')?.value?.trim();
  if (!url) return showToast('Please enter a URL to scan', 'error');

  const resultEl = document.getElementById('url-result');
  resultEl.innerHTML = renderLoading('Scanning URL for phishing indicators...');

  try {
    let result = await api.scanURL(url);
    if (!result) {
      const trusted = ['sbi.co.in', 'onlinesbi.sbi', 'hdfcbank.com', 'icicibank.com', 'google.com', 'paytm.com'];
      const isSafe = trusted.some(d => url.includes(d));
      result = isSafe ? demoData.urlScan.safe : demoData.urlScan.phishing;
    }
    resultEl.innerHTML = renderURLResult(result);
  } catch (err) {
    resultEl.innerHTML = renderURLResult(demoData.urlScan.phishing);
  }
}

async function handleUPIScan() {
  const recipient = document.getElementById('upi-recipient')?.value?.trim();
  const amount = parseFloat(document.getElementById('upi-amount')?.value);
  const context = document.getElementById('upi-context')?.value?.trim();
  const isNew = document.getElementById('upi-new-recipient')?.checked;

  if (!recipient || !amount) return showToast('Please fill in recipient and amount', 'error');

  const resultEl = document.getElementById('upi-result');
  resultEl.innerHTML = renderLoading('Checking transaction for fraud indicators...');

  const data = {
    recipient_upi: recipient,
    amount: amount,
    context: context || null,
    is_new_recipient: isNew,
  };

  try {
    let result = await api.scanUPI(data);
    if (!result) {
      const scamWords = ['receive', 'refund', 'cashback', 'qr', 'scan', 'otp', 'pin'];
      const isSuspicious = scamWords.some(w => (context || '').toLowerCase().includes(w)) || isNew;
      result = isSuspicious ? demoData.upiScan.fraud : demoData.upiScan.safe;
    }
    resultEl.innerHTML = renderUPIResult(result);
  } catch (err) {
    resultEl.innerHTML = renderUPIResult(demoData.upiScan.fraud);
  }
}

async function handlePhoneLookup() {
  const phone = document.getElementById('phone-input')?.value?.trim();
  if (!phone) return showToast('Please enter a phone number', 'error');

  const resultEl = document.getElementById('phone-result');
  resultEl.innerHTML = renderLoading('Looking up phone number in fraud database...');

  try {
    let result = await api.lookupNumber(phone);
    if (!result) {
      // Demo mode — check against trending numbers
      const match = demoData.trending.find(t => phone.includes(t.phone_number.replace(/[^\d]/g, '').slice(-10)));
      if (match) {
        result = {
          found: true,
          phone_number: match.phone_number,
          risk_score: match.risk_score,
          risk_level: match.risk_score >= 80 ? 'critical' : match.risk_score >= 60 ? 'high' : 'medium',
          total_reports: match.report_count,
          scam_types: match.scam_types,
          first_reported: new Date(Date.now() - 30 * 86400000).toISOString(),
          last_reported: match.last_reported,
          verdict: 'scam',
        };
      } else {
        result = {
          found: false,
          phone_number: phone,
          risk_score: 0,
          risk_level: 'low',
          total_reports: 0,
          scam_types: [],
          verdict: 'safe',
        };
      }
    }
    resultEl.innerHTML = renderPhoneResult(result);
  } catch (err) {
    resultEl.innerHTML = renderPhoneResult({
      found: false, phone_number: phone, risk_score: 0,
      risk_level: 'low', total_reports: 0, scam_types: [], verdict: 'safe',
    });
  }
}

// =============================================
// DASHBOARD
// =============================================
async function initDashboard() {
  // Load stats
  try {
    const stats = await api.getDashboardStats() || demoData.stats;
    updateDashboardStats(stats);
  } catch {
    updateDashboardStats(demoData.stats);
  }

  // Load activity feed
  try {
    const activity = await api.getRecentActivity() || demoData.recentActivity;
    renderActivityFeed(activity);
  } catch {
    renderActivityFeed(demoData.recentActivity);
  }

  // Draw charts
  initCharts();
}

function initCharts() {
  // Use IntersectionObserver to animate charts when visible
  const chartSection = document.querySelector('.dashboard__charts-row');
  if (!chartSection) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        drawPieChart('chart-pie', 'pie-legend');
        drawTrendChart('chart-trend');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.3 });

  observer.observe(chartSection);
}

function updateDashboardStats(stats) {
  const set = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = typeof val === 'number' ? val.toLocaleString() : val;
  };
  set('stat-total-scans', stats.total_scans);
  set('stat-threats', stats.threats_blocked);
  set('stat-reports', stats.community_reports);
  set('stat-rate', stats.threat_rate + '%');
}

function renderActivityFeed(items) {
  const feed = document.getElementById('activity-feed');
  if (!feed) return;

  const typeIcons = { text: '💬', url: '🔗', upi: '💳' };
  const verdictColors = {
    safe: 'var(--risk-low)',
    suspicious: 'var(--risk-medium)',
    dangerous: 'var(--risk-high)',
    scam: 'var(--risk-critical)',
  };

  feed.innerHTML = items.map(item => {
    const time = item.created_at ? timeAgo(new Date(item.created_at)) : '';
    return `
      <div class="activity-item">
        <div class="activity-item__icon activity-item__icon--${item.scan_type}">
          ${typeIcons[item.scan_type] || '📋'}
        </div>
        <div class="activity-item__content">
          <div class="activity-item__preview">${escapeHtml(item.input_preview || '')}</div>
          <div class="activity-item__meta">${item.scan_type.toUpperCase()} scan · ${time}</div>
        </div>
        <span class="activity-item__verdict" style="
          background: ${verdictColors[item.verdict]}20;
          color: ${verdictColors[item.verdict]};
        ">
          ${item.verdict}
        </span>
      </div>
    `;
  }).join('');
}

// =============================================
// INDIA FRAUD MAP
// =============================================
async function initFraudMap() {
  try {
    const data = await api.getHeatmap() || demoData.heatmap;
    renderIndiaMap(data, (stateName, stateData) => {
      renderStateDetail(stateName, stateData);
    });
  } catch {
    renderIndiaMap(demoData.heatmap, (stateName, stateData) => {
      renderStateDetail(stateName, stateData);
    });
  }
}

// =============================================
// COMMUNITY
// =============================================
async function initCommunity() {
  // Load trending
  try {
    const trending = await api.getTrending() || demoData.trending;
    renderTrending(trending);
  } catch {
    renderTrending(demoData.trending);
  }

  // Report form
  document.getElementById('report-form')?.addEventListener('submit', handleReport);
}

function renderTrending(items) {
  const list = document.getElementById('trending-list');
  if (!list) return;

  const scoreColors = (score) => {
    if (score >= 80) return 'var(--risk-critical)';
    if (score >= 60) return 'var(--risk-high)';
    if (score >= 40) return 'var(--risk-medium)';
    return 'var(--risk-low)';
  };

  list.innerHTML = items.map((item, i) => `
    <div class="trending-item">
      <div class="trending-item__rank">#${i + 1}</div>
      <div class="trending-item__info">
        <div class="trending-item__number">${item.phone_number}</div>
        <div class="trending-item__types">
          ${item.scam_types.map(t => `
            <span class="trending-item__type-tag">${t.replace(/_/g, ' ')}</span>
          `).join('')}
        </div>
      </div>
      <div style="text-align:right">
        <div class="trending-item__score" style="color: ${scoreColors(item.risk_score)}">${item.risk_score}%</div>
        <div class="trending-item__reports">${item.report_count} reports</div>
      </div>
    </div>
  `).join('');
}

async function handleReport(e) {
  e.preventDefault();
  const phone = document.getElementById('report-phone')?.value?.trim();
  const type = document.getElementById('report-type')?.value;
  const desc = document.getElementById('report-description')?.value?.trim();
  const state = document.getElementById('report-state')?.value;

  if (!phone || !desc) return showToast('Please fill required fields', 'error');

  const data = {
    phone_number: phone,
    scam_type: type,
    description: desc,
    location: state ? { state } : null,
  };

  try {
    const result = await api.submitReport(data);
    if (result) {
      showToast('Report submitted successfully! Thank you.', 'success');
    } else {
      showToast('Report recorded (demo mode). Thank you!', 'success');
    }
    e.target.reset();
  } catch (err) {
    showToast('Report recorded (demo mode). Thank you!', 'success');
    e.target.reset();
  }
}

// =============================================
// UTILITIES
// =============================================
function showToast(message, type = 'success') {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.className = `toast toast--${type}`;
  toast.textContent = message;
  document.body.appendChild(toast);

  setTimeout(() => toast.remove(), 3000);
}

function timeAgo(date) {
  const seconds = Math.floor((new Date() - date) / 1000);
  if (seconds < 60) return 'just now';
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// =============================================
// PWA INSTALLATION AND SERVICE WORKER
// =============================================
let deferredPrompt;

function initPwaInstall() {
  const installBtn = document.getElementById('pwa-install-btn');

  // Register Service Worker
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('/sw.js')
        .then(reg => {
          console.log('🛡️ Service Worker registered successfully scope:', reg.scope);
          reg.update();
        })
        .catch(err => console.error('🛡️ Service Worker registration failed:', err));
    });
  }

  // Detect if app is already running in standalone mode (installed)
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;
  if (isStandalone) {
    console.log('🛡️ Running in installed standalone mode.');
    if (installBtn) installBtn.style.display = 'none';
    return; // No need for install prompt if already installed
  }

  // Capture the install prompt event
  window.addEventListener('beforeinstallprompt', (e) => {
    // Prevent the default browser prompt
    e.preventDefault();
    // Save the event so it can be triggered later.
    deferredPrompt = e;
    // Show the install button in the UI
    if (installBtn) {
      installBtn.style.display = 'inline-flex';
      // Add a nice premium animation entry class
      installBtn.classList.add('animate-fade-in');
    }
  });

  // Handle click on the install button
  if (installBtn) {
    installBtn.addEventListener('click', async () => {
      if (!deferredPrompt) return;
      // Show the install prompt
      deferredPrompt.prompt();
      // Wait for the user to respond to the prompt
      const { outcome } = await deferredPrompt.userChoice;
      console.log(`🛡️ PWA installation user response: ${outcome}`);
      // Clear the deferred prompt variable
      deferredPrompt = null;
      // Hide the install button since prompt has been handled
      installBtn.style.display = 'none';
    });
  }

  // Listen for the appinstalled event
  window.addEventListener('appinstalled', (evt) => {
    console.log('🛡️ FraudShield AI was successfully installed!');
    if (installBtn) installBtn.style.display = 'none';
    showToast('FraudShield installed successfully!', 'success');
  });
}

// =============================================
// INITIALIZE
// =============================================
document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initHeroCounters();
  initScanCenter();
  initDashboard();
  initFraudMap();
  initCommunity();
  initPwaInstall();
  liveCallScanner.init();

  console.log('🛡️ FraudShield AI Dashboard loaded');
});
