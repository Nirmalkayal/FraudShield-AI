/**
 * FraudShield AI — Charts
 * Lightweight canvas-based charts (no external dependencies).
 * Draws pie chart and trend line chart on HTML5 canvas.
 */

const SAMPLE_SCAM_MIX = [
  { label: 'Digital Arrest', value: 28, color: '#f43f5e' },
  { label: 'KYC / Banking', value: 22, color: '#3b82f6' },
  { label: 'UPI Fraud', value: 18, color: '#f59e0b' },
  { label: 'Phishing Links', value: 14, color: '#8b5cf6' },
  { label: 'Lottery Scam', value: 10, color: '#06b6d4' },
  { label: 'Job / Investment', value: 8, color: '#10b981' },
];

/**
 * Draw an animated donut/pie chart for scam type distribution
 */
export function drawPieChart(canvasId, legendId) {
  const canvas = document.getElementById(canvasId);
  const legendEl = document.getElementById(legendId);
  if (!canvas || !legendEl) return;

  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const size = 280;
  canvas.width = size * dpr;
  canvas.height = size * dpr;
  canvas.style.width = size + 'px';
  canvas.style.height = size + 'px';
  ctx.scale(dpr, dpr);

  const data = SAMPLE_SCAM_MIX;

  const total = data.reduce((sum, d) => sum + d.value, 0);
  const cx = size / 2;
  const cy = size / 2;
  const outerR = 110;
  const innerR = 68;

  // Animate drawing
  let animProgress = 0;
  const animDuration = 1200;
  const startTime = performance.now();

  function animate(now) {
    const elapsed = now - startTime;
    animProgress = Math.min(elapsed / animDuration, 1);
    const ease = 1 - Math.pow(1 - animProgress, 3); // ease-out cubic

    ctx.clearRect(0, 0, size, size);

    let startAngle = -Math.PI / 2;
    const maxAngle = ease * Math.PI * 2;

    data.forEach((slice) => {
      const sliceAngle = (slice.value / total) * Math.PI * 2;
      const drawAngle = Math.min(sliceAngle, Math.max(0, maxAngle - (startAngle + Math.PI / 2)));

      if (drawAngle > 0) {
        ctx.beginPath();
        ctx.arc(cx, cy, outerR, startAngle, startAngle + drawAngle);
        ctx.arc(cx, cy, innerR, startAngle + drawAngle, startAngle, true);
        ctx.closePath();
        ctx.fillStyle = slice.color;
        ctx.fill();

        // Subtle shadow
        ctx.shadowColor = slice.color + '40';
        ctx.shadowBlur = 8;
        ctx.fill();
        ctx.shadowBlur = 0;
      }

      startAngle += sliceAngle;
    });

    // Center text
    ctx.fillStyle = '#f0f4f8';
    ctx.font = '800 28px "Inter", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(total + '%', cx, cy - 6);
    ctx.fillStyle = '#64748b';
    ctx.font = '500 11px "Inter", sans-serif';
    ctx.fillText('THREAT TYPES', cx, cy + 16);

    if (animProgress < 1) {
      requestAnimationFrame(animate);
    }
  }

  requestAnimationFrame(animate);

  // Render legend
  legendEl.innerHTML = data.map(d => `
    <div class="chart-legend-item">
      <span class="chart-legend-dot" style="background:${d.color}"></span>
      <span>${d.label} (${d.value}%)</span>
    </div>
  `).join('');
}


/**
 * Draw an animated trend line chart for daily scans
 */
export function drawTrendChart(canvasId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const width = 500;
  const height = 280;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = width + 'px';
  canvas.style.height = height + 'px';
  ctx.scale(dpr, dpr);

  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const scansData = [145, 198, 167, 234, 189, 256, 221];
  const threatsData = [38, 52, 41, 68, 47, 72, 58];

  const padding = { top: 20, right: 20, bottom: 40, left: 50 };
  const chartW = width - padding.left - padding.right;
  const chartH = height - padding.top - padding.bottom;
  const maxVal = Math.max(...scansData) * 1.15;

  // Animate
  let animProgress = 0;
  const animDuration = 1500;
  const startTime = performance.now();

  function animate(now) {
    const elapsed = now - startTime;
    animProgress = Math.min(elapsed / animDuration, 1);
    const ease = 1 - Math.pow(1 - animProgress, 3);

    ctx.clearRect(0, 0, width, height);

    // Grid lines
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.08)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = padding.top + (chartH / 4) * i;
      ctx.beginPath();
      ctx.moveTo(padding.left, y);
      ctx.lineTo(width - padding.right, y);
      ctx.stroke();

      // Y-axis labels
      const val = Math.round(maxVal - (maxVal / 4) * i);
      ctx.fillStyle = '#64748b';
      ctx.font = '500 10px "JetBrains Mono", monospace';
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ctx.fillText(val.toString(), padding.left - 10, y);
    }

    // X-axis labels
    const stepX = chartW / (days.length - 1);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    days.forEach((day, i) => {
      const x = padding.left + stepX * i;
      ctx.fillStyle = '#64748b';
      ctx.font = '500 11px "Inter", sans-serif';
      ctx.fillText(day, x, height - padding.bottom + 12);
    });

    // Helper to get point
    const getPoint = (data, i) => ({
      x: padding.left + stepX * i,
      y: padding.top + chartH - (data[i] / maxVal) * chartH * ease,
    });

    // Draw area + line for scans
    drawLine(ctx, scansData, getPoint, '#06b6d4', 'rgba(6, 182, 212, 0.08)', ease);

    // Draw area + line for threats
    drawLine(ctx, threatsData, getPoint, '#f43f5e', 'rgba(244, 63, 94, 0.06)', ease);

    // Legend in chart
    ctx.font = '600 11px "Inter", sans-serif';
    ctx.textAlign = 'left';
    
    // Scans legend
    ctx.fillStyle = '#06b6d4';
    ctx.beginPath();
    ctx.arc(padding.left + 10, padding.top + 8, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillText('Total Scans', padding.left + 20, padding.top + 4);

    // Threats legend
    ctx.fillStyle = '#f43f5e';
    ctx.beginPath();
    ctx.arc(padding.left + 120, padding.top + 8, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillText('Threats', padding.left + 130, padding.top + 4);

    if (animProgress < 1) {
      requestAnimationFrame(animate);
    }
  }

  requestAnimationFrame(animate);
}

function drawLine(ctx, data, getPoint, color, fillColor, ease) {
  const points = data.map((_, i) => getPoint(data, i));

  // Area fill
  ctx.beginPath();
  ctx.moveTo(points[0].x, points[0].y);
  for (let i = 1; i < points.length; i++) {
    const prev = points[i - 1];
    const curr = points[i];
    const cpx = (prev.x + curr.x) / 2;
    ctx.bezierCurveTo(cpx, prev.y, cpx, curr.y, curr.x, curr.y);
  }
  // Close area to bottom
  ctx.lineTo(points[points.length - 1].x, ctx.canvas.height / (window.devicePixelRatio || 1) - 40);
  ctx.lineTo(points[0].x, ctx.canvas.height / (window.devicePixelRatio || 1) - 40);
  ctx.closePath();
  ctx.fillStyle = fillColor;
  ctx.fill();

  // Line
  ctx.beginPath();
  ctx.moveTo(points[0].x, points[0].y);
  for (let i = 1; i < points.length; i++) {
    const prev = points[i - 1];
    const curr = points[i];
    const cpx = (prev.x + curr.x) / 2;
    ctx.bezierCurveTo(cpx, prev.y, cpx, curr.y, curr.x, curr.y);
  }
  ctx.strokeStyle = color;
  ctx.lineWidth = 2.5;
  ctx.stroke();

  // Dots
  points.forEach(p => {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fillStyle = '#0a0e1a';
    ctx.fill();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.stroke();
  });
}
