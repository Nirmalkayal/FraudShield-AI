/**
 * FraudShield AI — Demo Data
 * Sample content for non-scan dashboard sections when the backend is unavailable.
 */

export const demoData = {
  textScan: {
    scam: {
      risk_score: 92.4,
      risk_level: "critical",
      verdict: "scam",
      scam_category: "digital_arrest",
      confidence: 0.94,
      detected_keywords: [
        { keyword: "digital arrest", category: "digital_arrest", severity: "high" },
        { keyword: "CBI", category: "digital_arrest", severity: "high" },
        { keyword: "arrest warrant", category: "digital_arrest", severity: "high" },
        { keyword: "Aadhaar misuse", category: "digital_arrest", severity: "high" },
        { keyword: "immediately", category: "urgency", severity: "medium" },
      ],
      explanation: "⚠️ CRITICAL ALERT: This text strongly matches patterns of Digital Arrest Scam. Key danger signals: \"digital arrest\", \"CBI\", \"arrest warrant\". The message uses high-pressure tactics to create urgency.",
      recommendation: "🛑 STOP: No government agency conducts 'digital arrests' via phone/video call. Real police will never ask for money over the phone. Disconnect the call immediately and report to cybercrime.gov.in or call 1930."
    },
    safe: {
      risk_score: 5.2,
      risk_level: "low",
      verdict: "safe",
      scam_category: null,
      confidence: 0.12,
      detected_keywords: [],
      explanation: "This text appears to be safe. No significant scam indicators were detected.",
      recommendation: "No action needed. This message appears legitimate."
    }
  },

  urlScan: {
    phishing: {
      risk_score: 85.0,
      risk_level: "critical",
      verdict: "scam",
      is_phishing: true,
      confidence: 0.92,
      issues_found: [
        { issue: "Possible SBI impersonation", severity: "critical", detail: 'Domain contains "SBI" but is NOT the official SBI website. Official domains: onlinesbi.sbi, sbi.co.in' },
        { issue: "Suspicious top-level domain", severity: "high", detail: "The domain uses a TLD commonly associated with phishing sites." },
        { issue: "No HTTPS encryption", severity: "medium", detail: "The site does not use HTTPS. Legitimate banking sites always use HTTPS." },
      ],
      domain_info: { domain: "sbibank-verify.net", has_https: "false", entropy: "3.42", subdomain_count: "0" },
      safe_alternative: "https://onlinesbi.sbi",
      explanation: "🚨 This URL is likely a phishing site. Found 3 issue(s), including 2 critical/high severity. Do NOT enter any personal information on this site."
    },
    safe: {
      risk_score: 0,
      risk_level: "low",
      verdict: "safe",
      is_phishing: false,
      confidence: 0.35,
      issues_found: [],
      domain_info: { domain: "onlinesbi.sbi", has_https: "true", entropy: "2.81", subdomain_count: "0" },
      safe_alternative: null,
      explanation: "✅ This URL appears to be legitimate. No significant phishing indicators were found."
    }
  },

  upiScan: {
    fraud: {
      risk_score: 80.0,
      risk_level: "critical",
      verdict: "scam",
      warnings: [
        { warning: "QR Code / Payment Link Scam Detected", severity: "critical", detail: "Scammers claim you'll 'receive' money by scanning a QR code. In reality, QR codes ALWAYS SEND money, never receive." },
        { warning: "Very high amount to new recipient", severity: "critical", detail: "₹5,000 to a first-time recipient is extremely risky. Verify the recipient through an independent channel." },
      ],
      anomaly_detected: true,
      recommendation: "🛑 DO NOT proceed with this transaction. Multiple fraud indicators detected. If someone is asking you to make this payment, it is very likely a scam. Report to your bank and cybercrime.gov.in."
    },
    safe: {
      risk_score: 5.0,
      risk_level: "low",
      verdict: "safe",
      warnings: [],
      anomaly_detected: false,
      recommendation: "✅ No major fraud indicators detected. Always double-check the recipient's UPI ID before paying."
    }
  },

  trending: [
    { phone_number: "+91-98765-43210", report_count: 47, scam_types: ["digital_arrest", "impersonation"], risk_score: 94, last_reported: new Date().toISOString() },
    { phone_number: "+91-87654-32109", report_count: 31, scam_types: ["kyc_scam", "financial_fraud"], risk_score: 88, last_reported: new Date().toISOString() },
    { phone_number: "+91-76543-21098", report_count: 28, scam_types: ["lottery_scam"], risk_score: 82, last_reported: new Date().toISOString() },
    { phone_number: "+91-65432-10987", report_count: 19, scam_types: ["upi_fraud"], risk_score: 76, last_reported: new Date().toISOString() },
    { phone_number: "+91-54321-09876", report_count: 14, scam_types: ["job_scam", "phishing"], risk_score: 68, last_reported: new Date().toISOString() },
  ],

  heatmap: [
    { state: "Maharashtra", report_count: 245, top_scam_type: "digital_arrest", risk_level: "critical" },
    { state: "Delhi", report_count: 198, top_scam_type: "kyc_scam", risk_level: "critical" },
    { state: "Karnataka", report_count: 167, top_scam_type: "financial_fraud", risk_level: "high" },
    { state: "Tamil Nadu", report_count: 143, top_scam_type: "impersonation", risk_level: "high" },
    { state: "Uttar Pradesh", report_count: 189, top_scam_type: "lottery_scam", risk_level: "critical" },
    { state: "Telangana", report_count: 134, top_scam_type: "upi_fraud", risk_level: "high" },
    { state: "West Bengal", report_count: 112, top_scam_type: "job_scam", risk_level: "high" },
    { state: "Rajasthan", report_count: 98, top_scam_type: "financial_fraud", risk_level: "medium" },
    { state: "Gujarat", report_count: 121, top_scam_type: "kyc_scam", risk_level: "high" },
    { state: "Madhya Pradesh", report_count: 87, top_scam_type: "lottery_scam", risk_level: "medium" },
    { state: "Kerala", report_count: 76, top_scam_type: "phishing", risk_level: "medium" },
    { state: "Punjab", report_count: 89, top_scam_type: "digital_arrest", risk_level: "medium" },
    { state: "Haryana", report_count: 93, top_scam_type: "financial_fraud", risk_level: "medium" },
    { state: "Bihar", report_count: 67, top_scam_type: "lottery_scam", risk_level: "medium" },
    { state: "Andhra Pradesh", report_count: 104, top_scam_type: "upi_fraud", risk_level: "high" },
    { state: "Odisha", report_count: 54, top_scam_type: "job_scam", risk_level: "low" },
    { state: "Jharkhand", report_count: 61, top_scam_type: "financial_fraud", risk_level: "medium" },
    { state: "Assam", report_count: 43, top_scam_type: "impersonation", risk_level: "low" },
    { state: "Chhattisgarh", report_count: 38, top_scam_type: "lottery_scam", risk_level: "low" },
    { state: "Uttarakhand", report_count: 45, top_scam_type: "kyc_scam", risk_level: "low" },
    { state: "Goa", report_count: 29, top_scam_type: "phishing", risk_level: "low" },
    { state: "Himachal Pradesh", report_count: 31, top_scam_type: "financial_fraud", risk_level: "low" },
    { state: "Jammu and Kashmir", report_count: 27, top_scam_type: "impersonation", risk_level: "low" },
    { state: "Tripura", report_count: 18, top_scam_type: "job_scam", risk_level: "low" },
    { state: "Meghalaya", report_count: 15, top_scam_type: "phishing", risk_level: "low" },
    { state: "Manipur", report_count: 12, top_scam_type: "lottery_scam", risk_level: "low" },
    { state: "Nagaland", report_count: 10, top_scam_type: "impersonation", risk_level: "low" },
    { state: "Arunachal Pradesh", report_count: 8, top_scam_type: "financial_fraud", risk_level: "low" },
    { state: "Mizoram", report_count: 7, top_scam_type: "phishing", risk_level: "low" },
    { state: "Sikkim", report_count: 5, top_scam_type: "lottery_scam", risk_level: "low" },
  ],

  recentActivity: [
    { id: "1", scan_type: "text", is_threat: true, risk_score: 94, risk_level: "critical", verdict: "scam", input_preview: "Digital arrest warrant issued against your Aadhaar...", created_at: new Date(Date.now() - 5 * 60000).toISOString() },
    { id: "2", scan_type: "url", is_threat: false, risk_score: 5, risk_level: "low", verdict: "safe", input_preview: "https://onlinesbi.sbi/login", created_at: new Date(Date.now() - 18 * 60000).toISOString() },
    { id: "3", scan_type: "upi", is_threat: true, risk_score: 80, risk_level: "critical", verdict: "scam", input_preview: "UPI: refund-support@paytm - ₹5000", created_at: new Date(Date.now() - 32 * 60000).toISOString() },
    { id: "4", scan_type: "text", is_threat: true, risk_score: 85, risk_level: "critical", verdict: "scam", input_preview: "Your KYC has expired. Update within 24 hours or account blocked...", created_at: new Date(Date.now() - 45 * 60000).toISOString() },
    { id: "5", scan_type: "url", is_threat: true, risk_score: 88, risk_level: "critical", verdict: "scam", input_preview: "https://hdfc-secure-login.xyz/verify", created_at: new Date(Date.now() - 60 * 60000).toISOString() },
  ],

  stats: {
    total_scans: 1247,
    threats_blocked: 342,
    community_reports: 589,
    active_users: 156,
    today_scans: 47,
    today_threats: 12,
    threat_rate: 27.4,
  },
};

export const exampleInputs = {
  text: `URGENT: This is CBI calling. A parcel has been seized at Mumbai customs with drugs and your Aadhaar card was found inside. You are under digital arrest. An FIR has been registered against you for money laundering. To get a clearance certificate, you must stay on video call and transfer the security deposit immediately. Do not tell anyone or legal action will be taken. Your case is being handled by the Enforcement Directorate.`,

  url: "http://sbibank-verify.net/update-kyc",

  upi: {
    recipient_upi: "refund-support@paytm",
    amount: 5000,
    context: "Scan QR code to receive refund of ₹5000",
    is_new_recipient: true,
  },
};
