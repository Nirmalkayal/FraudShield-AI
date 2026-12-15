/**
 * FraudShield AI — India Fraud Map
 * Simplified India state map using positioned elements.
 * Each state is a clickable card showing fraud data.
 */

export function renderIndiaMap(heatmapData, onStateClick) {
  const container = document.getElementById('india-map-container');
  if (!container) return;

  // Build a lookup
  const dataMap = {};
  heatmapData.forEach(d => { dataMap[d.state] = d; });

  // Create a grid-based representation of India
  const states = [
    { name: "Jammu and Kashmir", short: "JK", row: 0, col: 2 },
    { name: "Himachal Pradesh", short: "HP", row: 1, col: 2 },
    { name: "Punjab", short: "PB", row: 1, col: 1 },
    { name: "Uttarakhand", short: "UK", row: 1, col: 3 },
    { name: "Haryana", short: "HR", row: 2, col: 1 },
    { name: "Delhi", short: "DL", row: 2, col: 2 },
    { name: "Uttar Pradesh", short: "UP", row: 2, col: 3 },
    { name: "Rajasthan", short: "RJ", row: 3, col: 0 },
    { name: "Bihar", short: "BR", row: 2, col: 4 },
    { name: "Sikkim", short: "SK", row: 1, col: 5 },
    { name: "Arunachal Pradesh", short: "AR", row: 1, col: 6 },
    { name: "Nagaland", short: "NL", row: 2, col: 6 },
    { name: "Manipur", short: "MN", row: 3, col: 6 },
    { name: "Mizoram", short: "MZ", row: 4, col: 6 },
    { name: "Tripura", short: "TR", row: 4, col: 5 },
    { name: "Meghalaya", short: "ML", row: 2, col: 5 },
    { name: "Assam", short: "AS", row: 1.5, col: 5.5 },
    { name: "West Bengal", short: "WB", row: 3, col: 4 },
    { name: "Jharkhand", short: "JH", row: 3, col: 3.5 },
    { name: "Odisha", short: "OD", row: 4, col: 3.5 },
    { name: "Chhattisgarh", short: "CG", row: 4, col: 2.5 },
    { name: "Madhya Pradesh", short: "MP", row: 3, col: 1.5 },
    { name: "Gujarat", short: "GJ", row: 4, col: 0 },
    { name: "Maharashtra", short: "MH", row: 5, col: 1 },
    { name: "Telangana", short: "TS", row: 5, col: 2.5 },
    { name: "Andhra Pradesh", short: "AP", row: 6, col: 2.5 },
    { name: "Karnataka", short: "KA", row: 6, col: 1.5 },
    { name: "Goa", short: "GA", row: 5.5, col: 0.5 },
    { name: "Kerala", short: "KL", row: 7, col: 1.5 },
    { name: "Tamil Nadu", short: "TN", row: 7, col: 2.5 },
  ];

  const riskColors = {
    critical: { bg: 'rgba(244, 63, 94, 0.35)', border: 'rgba(244, 63, 94, 0.6)', glow: '0 0 12px rgba(244, 63, 94, 0.4)' },
    high: { bg: 'rgba(249, 115, 22, 0.3)', border: 'rgba(249, 115, 22, 0.5)', glow: '0 0 8px rgba(249, 115, 22, 0.3)' },
    medium: { bg: 'rgba(245, 158, 11, 0.25)', border: 'rgba(245, 158, 11, 0.4)', glow: 'none' },
    low: { bg: 'rgba(16, 185, 129, 0.2)', border: 'rgba(16, 185, 129, 0.35)', glow: 'none' },
  };

  // Build grid
  const mapHtml = `
    <div style="
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      grid-template-rows: repeat(8, 1fr);
      gap: 4px;
      width: 100%;
      max-width: 560px;
      aspect-ratio: 7/8;
    ">
      ${states.map(s => {
        const data = dataMap[s.name];
        const risk = data?.risk_level || 'low';
        const colors = riskColors[risk];
        const count = data?.report_count || 0;

        return `
          <div class="map-state"
            data-state="${s.name}"
            style="
              grid-column: ${Math.round(s.col) + 1};
              grid-row: ${Math.round(s.row) + 1};
              background: ${colors.bg};
              border: 1px solid ${colors.border};
              border-radius: 8px;
              padding: 6px;
              cursor: pointer;
              display: flex;
              flex-direction: column;
              align-items: center;
              justify-content: center;
              text-align: center;
              transition: all 0.2s ease;
              box-shadow: ${colors.glow};
              min-height: 52px;
            "
            onmouseenter="this.style.transform='scale(1.08)'; this.style.zIndex='10'"
            onmouseleave="this.style.transform='scale(1)'; this.style.zIndex='1'"
          >
            <div style="font-weight:700; font-size:0.75rem; line-height:1.1">${s.short}</div>
            <div style="font-size:0.6rem; color:var(--text-muted); font-family:var(--font-mono)">${count}</div>
          </div>
        `;
      }).join('')}
    </div>
  `;

  container.innerHTML = mapHtml;

  // Add click handlers
  container.querySelectorAll('.map-state').forEach(el => {
    el.addEventListener('click', () => {
      const stateName = el.dataset.state;
      const data = dataMap[stateName];
      if (onStateClick) onStateClick(stateName, data);
    });
  });
}

/**
 * Render state detail panel
 */
export function renderStateDetail(stateName, data) {
  const detailEl = document.getElementById('map-details');
  if (!detailEl) return;

  if (!data) {
    detailEl.innerHTML = `
      <div class="state-detail">
        <div class="state-detail__name">${stateName}</div>
        <p style="color: var(--text-secondary); font-size: 0.9rem;">No fraud data available for this state.</p>
      </div>
    `;
    return;
  }

  const riskColors = {
    critical: 'var(--risk-critical)',
    high: 'var(--risk-high)',
    medium: 'var(--risk-medium)',
    low: 'var(--risk-low)',
  };

  detailEl.innerHTML = `
    <div class="state-detail">
      <div class="state-detail__name">${stateName}</div>
      <div class="state-detail__stat">
        <span class="state-detail__stat-label">Risk Level</span>
        <span class="state-detail__stat-value" style="color: ${riskColors[data.risk_level]}">${data.risk_level.toUpperCase()}</span>
      </div>
      <div class="state-detail__stat">
        <span class="state-detail__stat-label">Total Reports</span>
        <span class="state-detail__stat-value">${data.report_count}</span>
      </div>
      <div class="state-detail__stat">
        <span class="state-detail__stat-label">Top Scam Type</span>
        <span class="state-detail__stat-value">${formatScamType(data.top_scam_type)}</span>
      </div>
      <div style="margin-top: var(--space-lg); padding: var(--space-md); background: rgba(6, 182, 212, 0.08); border-radius: var(--radius-md); border-left: 3px solid var(--accent-cyan);">
        <p style="font-size: 0.8rem; color: var(--text-secondary);">
          ${getStateAdvice(data.risk_level, data.top_scam_type)}
        </p>
      </div>
    </div>
  `;
}

function formatScamType(type) {
  const names = {
    digital_arrest: '🚔 Digital Arrest',
    kyc_scam: '🏦 KYC Fraud',
    financial_fraud: '💰 Financial Fraud',
    upi_fraud: '📱 UPI Fraud',
    lottery_scam: '🎰 Lottery Scam',
    impersonation: '🎭 Impersonation',
    phishing: '🔗 Phishing',
    job_scam: '💼 Job Scam',
    fake_app: '📲 Fake App',
  };
  return names[type] || type;
}

function getStateAdvice(risk, scamType) {
  if (risk === 'critical') {
    return `⚠️ This state has critically high fraud activity. ${formatScamType(scamType)} is the most reported scam type. Stay extra vigilant and report suspicious calls to 1930.`;
  } else if (risk === 'high') {
    return `🚨 High fraud activity detected. Be cautious of ${formatScamType(scamType).toLowerCase()} attempts in this region.`;
  } else if (risk === 'medium') {
    return `⚡ Moderate fraud reports. The most common scam here is ${formatScamType(scamType).toLowerCase()}.`;
  }
  return `✅ Relatively low fraud activity in this state. Continue to stay vigilant.`;
}
