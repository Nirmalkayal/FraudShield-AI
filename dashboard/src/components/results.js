/**
 * FraudShield AI — Result Renderer
 * Renders scan results into beautiful UI cards with risk gauges.
 */

/**
 * Create an animated risk gauge SVG
 */
export function createRiskGauge(score, riskLevel) {
  const radius = 48;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  const colors = {
    low: '#10b981',
    medium: '#f59e0b',
    high: '#f97316',
    critical: '#f43f5e',
  };
  const color = colors[riskLevel] || colors.medium;

  return `
    <div class="risk-gauge">
      <svg class="risk-gauge__svg" viewBox="0 0 120 120">
        <circle class="risk-gauge__bg" cx="60" cy="60" r="${radius}" />
        <circle class="risk-gauge__fill" cx="60" cy="60" r="${radius}"
          stroke="${color}"
          stroke-dasharray="${circumference}"
          stroke-dashoffset="${offset}"
          style="filter: drop-shadow(0 0 6px ${color}80);"
        />
      </svg>
      <div class="risk-gauge__text">
        <div class="risk-gauge__score" style="color: ${color}">${escapeHtml(score)}</div>
        <div class="risk-gauge__label">Risk Score</div>
      </div>
    </div>
  `;
}

/**
 * Render text scan result
 */
export function renderTextResult(result) {
  const keywordsHtml = result.detected_keywords?.length
    ? `<div class="result-card__section">
        <div class="result-card__section-title">Detected Keywords</div>
        <div class="keyword-list">
          ${result.detected_keywords.map(k => `
            <span class="keyword-tag keyword-tag--${escapeHtml(k.severity)}">${escapeHtml(k.keyword)}</span>
          `).join('')}
        </div>
      </div>`
    : '';

  const categoryBadge = result.scam_category
    ? `<span class="keyword-tag keyword-tag--high" style="font-size:0.75rem">${escapeHtml(formatCategory(result.scam_category))}</span>`
    : '';
  const verdict = escapeHtml(result.verdict);

  return `
    <div class="result-card result-card--${verdict}">
      <div class="result-card__header">
        <span class="result-card__verdict verdict--${verdict}">
          ${getVerdictIcon(result.verdict)} ${verdict}
        </span>
        ${categoryBadge}
      </div>

      ${createRiskGauge(result.risk_score, result.risk_level)}

      ${keywordsHtml}

      <div class="result-card__section">
        <div class="result-card__section-title">Analysis</div>
        <p class="result-card__explanation">${escapeHtml(result.explanation)}</p>
      </div>

      <div class="result-card__section">
        <div class="result-card__section-title">Recommendation</div>
        <div class="result-card__recommendation">${escapeHtml(result.recommendation)}</div>
      </div>

      <div class="result-card__section">
        <div class="result-card__section-title">Confidence</div>
        <p class="result-card__explanation">${escapeHtml((result.confidence * 100).toFixed(1))}% confidence</p>
      </div>
    </div>
  `;
}

/**
 * Render URL scan result
 */
export function renderURLResult(result) {
  const issuesHtml = result.issues_found?.length
    ? `<div class="result-card__section">
        <div class="result-card__section-title">Issues Found (${escapeHtml(result.issues_found.length)})</div>
        <div class="issue-list">
          ${result.issues_found.map(i => `
            <div class="issue-item issue-item--${escapeHtml(i.severity)}">
              <div class="issue-item__title">${escapeHtml(i.issue)}</div>
              <div class="issue-item__detail">${escapeHtml(i.detail)}</div>
            </div>
          `).join('')}
        </div>
      </div>`
    : '';

  const safeAlternative = result.safe_alternative == null ? '' : String(result.safe_alternative);
  const safeAltHtml = safeAlternative
    ? `<div class="safe-alternative">
        <div class="safe-alternative__label">✅ Safe Alternative</div>
        ${safeAlternative.startsWith('https://')
          ? `<a class="safe-alternative__url" href="${escapeHtml(safeAlternative)}" target="_blank" rel="noopener">${escapeHtml(safeAlternative)}</a>`
          : `<span class="safe-alternative__url">${escapeHtml(safeAlternative)}</span>`}
      </div>`
    : '';
  const verdict = escapeHtml(result.verdict);

  return `
    <div class="result-card result-card--${verdict}">
      <div class="result-card__header">
        <span class="result-card__verdict verdict--${verdict}">
          ${getVerdictIcon(result.verdict)} ${result.is_phishing ? 'PHISHING' : verdict}
        </span>
      </div>

      ${createRiskGauge(result.risk_score, result.risk_level)}

      <div class="result-card__section">
        <div class="result-card__section-title">Domain Info</div>
        <div style="font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-secondary); margin-bottom: var(--space-sm);">
          ${escapeHtml(result.domain_info?.domain || 'Unknown')}
        </div>
      </div>

      ${issuesHtml}

      <div class="result-card__section">
        <div class="result-card__section-title">Analysis</div>
        <p class="result-card__explanation">${escapeHtml(result.explanation)}</p>
      </div>

      ${safeAltHtml}
    </div>
  `;
}

/**
 * Render UPI scan result
 */
export function renderUPIResult(result) {
  const warningsHtml = result.warnings?.length
    ? `<div class="result-card__section">
        <div class="result-card__section-title">Warnings (${escapeHtml(result.warnings.length)})</div>
        <div class="issue-list">
          ${result.warnings.map(w => `
            <div class="issue-item issue-item--${escapeHtml(w.severity)}">
              <div class="issue-item__title">${escapeHtml(w.warning)}</div>
              <div class="issue-item__detail">${escapeHtml(w.detail)}</div>
            </div>
          `).join('')}
        </div>
      </div>`
    : '';

  return `
    <div class="result-card result-card--${escapeHtml(result.verdict)}">
      <div class="result-card__header">
        <span class="result-card__verdict verdict--${escapeHtml(result.verdict)}">
          ${getVerdictIcon(result.verdict)} ${escapeHtml(result.verdict)}
        </span>
        ${result.anomaly_detected ? '<span class="keyword-tag keyword-tag--high">Anomaly Detected</span>' : ''}
      </div>

      ${createRiskGauge(result.risk_score, result.risk_level)}

      ${warningsHtml}

      <div class="result-card__section">
        <div class="result-card__section-title">Recommendation</div>
        <div class="result-card__recommendation">${escapeHtml(result.recommendation)}</div>
      </div>
    </div>
  `;
}

/**
 * Render phone number lookup result
 */
export function renderPhoneResult(result) {
  const reports = result.total_reports ?? 0;
  if (reports === 0) {
    return `
      <div class="result-card result-card--safe">
        <div class="result-card__header">
          <span class="result-card__verdict verdict--safe">✅ CLEAN</span>
        </div>
        ${createRiskGauge(0, 'low')}
        <div class="result-card__section">
          <div class="result-card__section-title">Phone Number</div>
          <div style="font-family: var(--font-mono); font-size: 1rem; font-weight: 600; margin-bottom: var(--space-sm);">
            ${escapeHtml(result.phone_number)}
          </div>
        </div>
        <div class="result-card__section">
          <div class="result-card__recommendation">
            ✅ This number has not been reported in our fraud database. However, always stay cautious with unknown callers.
          </div>
        </div>
      </div>
    `;
  }

  const verdict = result.risk_level === 'critical' ? 'scam' : result.risk_level === 'high' ? 'dangerous' : 'suspicious';

  const typeTags = result.scam_categories?.map(t =>
    `<span class="keyword-tag keyword-tag--high">${escapeHtml(t.replace(/_/g, ' '))}</span>`
  ).join('') || '';

  const timeInfo = result.first_reported
    ? `<div class="result-card__section">
        <div class="result-card__section-title">Report Timeline</div>
        <div style="display: flex; justify-content: space-between; font-size: 0.82rem; color: var(--text-secondary);">
          <span>First: ${escapeHtml(new Date(result.first_reported).toLocaleDateString('en-IN'))}</span>
          <span>Latest: ${escapeHtml(new Date(result.last_reported).toLocaleDateString('en-IN'))}</span>
        </div>
       </div>`
    : '';

  return `
    <div class="result-card result-card--${verdict}">
      <div class="result-card__header">
        <span class="result-card__verdict verdict--${verdict}">
          ${getVerdictIcon(verdict)} ${verdict}
        </span>
        <span style="font-size: 0.8rem; color: var(--text-muted);">
          ${escapeHtml(reports)} report${reports !== 1 ? 's' : ''}
        </span>
      </div>

      ${createRiskGauge(result.risk_score, result.risk_level)}

      <div class="result-card__section">
        <div class="result-card__section-title">Phone Number</div>
        <div style="font-family: var(--font-mono); font-size: 1rem; font-weight: 600; margin-bottom: var(--space-sm);">
          ${escapeHtml(result.phone_number)}
        </div>
      </div>

      <div class="result-card__section">
        <div class="result-card__section-title">Reported Scam Types</div>
        <div class="keyword-list">${typeTags}</div>
      </div>

      ${timeInfo}

      <div class="result-card__section">
        <div class="result-card__recommendation">
          ⚠️ This number has been reported ${escapeHtml(reports)} time${reports !== 1 ? 's' : ''}.
          Do NOT share OTP, UPI PIN, or personal details. Report to Cybercrime helpline: 1930
        </div>
      </div>
    </div>
  `;
}

export function showScannerError(container, retryHandler, message = 'Could not reach the scanner') {
  container.innerHTML = `
    <div class="result-card">
      <div class="result-card__section-title" data-scanner-error-message></div>
      <button class="btn btn--secondary" type="button" data-scanner-retry>Retry</button>
    </div>
  `;
  container.querySelector('[data-scanner-error-message]').textContent = message;
  container.querySelector('[data-scanner-retry]')?.addEventListener('click', retryHandler);
}

/**
 * Render loading state
 */
export function renderLoading(message = 'Analyzing...') {
  return `
    <div class="scan-loading">
      <div class="scan-loading__spinner"></div>
      <div class="scan-loading__text">${escapeHtml(message)}</div>
    </div>
  `;
}

// === Helpers ===

function getVerdictIcon(verdict) {
  const icons = {
    safe: '✅',
    suspicious: '⚡',
    dangerous: '🚨',
    scam: '⚠️',
  };
  return icons[verdict] || '❓';
}

function formatCategory(cat) {
  return cat?.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()) || '';
}

function escapeHtml(value) {
  const div = document.createElement('div');
  div.textContent = String(value ?? '');
  return div.innerHTML;
}
