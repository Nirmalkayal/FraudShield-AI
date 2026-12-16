/**
 * FraudShield AI — Live Call Scanner & Simulator
 * Handles real-time Speech-to-Text via Web Speech API and
 * India-specific scam call dialog simulations with dynamic threat analysis.
 */

import { api, getApiErrorMessage } from '../services/api.js';
import { renderTextResult, renderLoading, showScannerError } from './results.js';

// Pre-configured Indian scam call script scenarios for demonstration
const SCAM_SCRIPTS = {
  digital_arrest: [
    { sender: 'caller', text: "Hello, am I speaking with the owner of this number?" },
    { sender: 'you', text: "Yes, who is this?" },
    { sender: 'caller', text: "I am calling from the CBI Cyber Crime Investigation Department in Delhi. My name is Inspector Ramesh Kumar." },
    { sender: 'you', text: "CBI? Why are you calling me?" },
    { sender: 'caller', text: "A DHL parcel sent from Mumbai to Cambodia in your name was intercepted at customs. It contains 5 expired passports, 3 laptop computers, and 150 grams of MDMA narcotics." },
    { sender: 'you', text: "This is a mistake! I did not send any parcel." },
    { sender: 'caller', text: "Your Aadhaar Card number was linked to this parcel shipment. This is a severe offense involving international narcotics smuggling and money laundering." },
    { sender: 'you', text: "Oh my god. I don't know anything about this drugs case." },
    { sender: 'caller', text: "To verify your innocence, you are under Digital Arrest. You must stay on video call with us, close your doors, and do not contact anyone else or you will face immediate imprisonment." },
    { sender: 'you', text: "Okay, please help me clear my name." },
    { sender: 'caller', text: "We have checked your bank accounts. You must transfer your entire savings of ₹2,50,000 to the Supreme Court's safe verification account immediately for clearance. We will refund it in 15 minutes once verified." }
  ],
  kyc_block: [
    { sender: 'caller', text: "Hello, I am calling from State Bank of India main branch customer service. I am the Senior Account Manager." },
    { sender: 'you', text: "Yes, tell me. Is there a problem?" },
    { sender: 'caller', text: "Sir, your bank account and debit card are expiring today because your KYC verification has been pending for the last 6 months." },
    { sender: 'you', text: "KYC pending? Can I do it at my bank branch tomorrow?" },
    { sender: 'caller', text: "No sir, your card will be permanently blocked within 2 hours. You cannot withdraw any money. To help you immediately, I can update your KYC online right now." },
    { sender: 'you', text: "Okay, what do I need to do?" },
    { sender: 'caller', text: "Please download the AnyDesk application from the Play Store so I can verify your bank documents securely." },
    { sender: 'you', text: "Is AnyDesk safe? It is a remote screen sharing application." },
    { sender: 'caller', text: "Do not worry, sir, this is standard SBI banking procedure. Open the app and tell me the 9-digit code. After that, you will receive a 6-digit OTP code on your SMS. Share that OTP immediately." }
  ],
  upi_refund: [
    { sender: 'caller', text: "Hello, congratulations! I am calling from PhonePe Rewards Department." },
    { sender: 'you', text: "Thank you. What rewards?" },
    { sender: 'caller', text: "You have won a scratch card cashback refund of ₹5,000 for your recent transactions." },
    { sender: 'you', text: "Wow, how do I get this cashback?" },
    { sender: 'caller', text: "I am sending a payment scan code on your WhatsApp. Please open the image, scan it in your UPI app, and click Pay." },
    { sender: 'you', text: "But if I click Pay, it will deduct money from my account, right?" },
    { sender: 'caller', text: "No, no, sir. This is a special receive-money UPI link. Once you scan the QR code, just enter your UPI PIN. The ₹5,000 will be instantly credited to your bank account." }
  ]
};

class LiveCallScanner {
  constructor() {
    this.micBtn = null;
    this.statusEl = null;
    this.simBtn = null;
    this.scriptSelect = null;
    this.transcriptBody = null;
    this.resultPanel = null;
    this.pulseDot = null;

    this.recognition = null;
    this.isRecording = false;
    this.isSimulating = false;
    this.simTimeoutIds = [];
    this.accumulatedText = "";
    this.lastAnalyzedLength = 0;
    this.lastError = null;
  }

  init() {
    this.micBtn = document.getElementById('livecall-mic-btn');
    this.statusEl = document.getElementById('livecall-status');
    this.simBtn = document.getElementById('livecall-sim-btn');
    this.scriptSelect = document.getElementById('livecall-script-select');
    this.transcriptBody = document.getElementById('livecall-transcript');
    this.resultPanel = document.getElementById('livecall-analysis-result');
    this.pulseDot = document.getElementById('livecall-pulse');

    if (!this.micBtn) return; // Tab not active or page structure changed

    // Bind event handlers
    this.micBtn.addEventListener('click', () => this.toggleMicrophone());
    this.simBtn.addEventListener('click', () => this.startSimulation());

    // Setup speech recognition
    this.setupSpeechRecognition();
  }

  setupSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      this.statusEl.textContent = "STT Error: Browser not supported. Use simulator.";
      this.micBtn.disabled = true;
      this.micBtn.style.opacity = '0.5';
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.continuous = true;
    this.recognition.interimResults = true;
    this.recognition.lang = 'en-IN'; // Indian English/Hindi mix support

    this.recognition.onstart = () => {
      this.isRecording = true;
      this.micBtn.classList.add('recording');
      this.micBtn.querySelector('span').textContent = "Stop Live Scan";
      this.statusEl.textContent = "Listening call audio...";
      this.statusEl.className = "livecall-status recording";
      this.pulseDot.style.display = 'inline-block';
      this.pulseDot.className = 'pulse-dot';
      
      // Clear transcript if it was a placeholder
      if (this.transcriptBody.querySelector('.transcript-placeholder')) {
        this.transcriptBody.innerHTML = '';
      }
    };

    this.recognition.onend = () => {
      this.isRecording = false;
      this.micBtn.classList.remove('recording');
      this.micBtn.querySelector('span').textContent = "Start Live Call Scan";
      if (!this.isSimulating && !this.lastError) {
        this.statusEl.textContent = "Status: Idle";
        this.statusEl.className = "livecall-status";
        this.pulseDot.style.display = 'none';
      }
    };

    this.recognition.onresult = (event) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript + ' ';
        } else {
          interimTranscript += event.results[i][0].transcript;
        }
      }

      if (finalTranscript.trim()) {
        this.addTranscriptBubble('caller', finalTranscript.trim());
        this.accumulatedText += finalTranscript.trim() + " ";
        this.analyzeLiveText(this.accumulatedText.trim());
      }
    };

    this.recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error);
      if (event.error === 'not-allowed') {
        this.lastError = "Mic Permission Denied";
      } else {
        this.lastError = `Error: ${event.error}`;
      }
      this.statusEl.textContent = this.lastError;
      this.stopAll();
    };
  }

  toggleMicrophone() {
    if (this.isSimulating) this.stopSimulation();

    if (this.isRecording) {
      this.recognition.stop();
    } else {
      this.lastError = null;
      this.accumulatedText = "";
      this.lastAnalyzedLength = 0;
      this.transcriptBody.innerHTML = '';
      this.resultPanel.innerHTML = `
        <div class="result-card result-card--safe" style="text-align: center; padding: 2rem;">
          <span style="font-size: 3rem; display: block; margin-bottom: 1rem;">🛡️</span>
          <h4>Analyzing Live Stream</h4>
          <p style="color: var(--text-secondary); font-size: 0.9rem;">Speak or play a caller stream to see live threat warnings.</p>
        </div>
      `;
      try {
        this.recognition.start();
      } catch (err) {
        console.error("Failed to start speech recognition:", err);
      }
    }
  }

  addTranscriptBubble(sender, text) {
    // Check if the placeholder message exists and remove it
    const placeholder = this.transcriptBody.querySelector('.transcript-placeholder');
    if (placeholder) placeholder.remove();

    const bubble = document.createElement('div');
    bubble.className = `transcript-bubble transcript-bubble--${sender}`;

    const senderName = sender === 'caller' ? 'Caller / Agent' : 'You';
    bubble.innerHTML = `
      <span class="transcript-bubble__sender">${senderName}</span>
      <span class="transcript-bubble__text">${this.escapeHtml(text)}</span>
    `;

    this.transcriptBody.appendChild(bubble);
    
    // Auto scroll to bottom
    this.transcriptBody.scrollTop = this.transcriptBody.scrollHeight;
  }

  async analyzeLiveText(text) {
    // Avoid double-firing identical lengths
    if (text.length <= this.lastAnalyzedLength) return;
    this.lastAnalyzedLength = text.length;

    // Show small analyzing loader inside threat box if no analysis yet
    const loader = this.resultPanel.querySelector('.scan-loading');
    if (!loader && this.resultPanel.querySelector('.result-card--safe')) {
      this.resultPanel.innerHTML = renderLoading('Analyzing live speech...');
    }

    try {
      const result = await api.scanText(text);
      if (!result) {
        return showScannerError(this.resultPanel, () => {
          this.lastAnalyzedLength = Math.max(0, text.length - 1);
          this.analyzeLiveText(text);
        });
      }
      this.resultPanel.innerHTML = renderTextResult(result);
    } catch (err) {
      showScannerError(this.resultPanel, () => {
        this.lastAnalyzedLength = Math.max(0, text.length - 1);
        this.analyzeLiveText(text);
      }, getApiErrorMessage(err));
    }
  }

  startSimulation() {
    this.stopAll();
    this.lastError = null;

    const scriptKey = this.scriptSelect.value;
    const script = SCAM_SCRIPTS[scriptKey];
    if (!script) return;

    this.isSimulating = true;
    this.statusEl.textContent = "Simulating scam call dialogue...";
    this.statusEl.className = "livecall-status simulating";
    this.pulseDot.style.display = 'inline-block';
    this.pulseDot.className = 'pulse-dot pulse-dot--cyan';
    this.transcriptBody.innerHTML = '';
    this.accumulatedText = "";
    this.lastAnalyzedLength = 0;

    let delay = 500;

    script.forEach((dialog, index) => {
      const timeoutId = setTimeout(() => {
        this.addTranscriptBubble(dialog.sender, dialog.text);
        
        // Feed the caller text into the ML analyzer
        if (dialog.sender === 'caller') {
          this.accumulatedText += dialog.text + " ";
          this.analyzeLiveText(this.accumulatedText.trim());
        }

        // Check if this is the last entry in the script
        if (index === script.length - 1) {
          this.stopSimulation();
        }
      }, delay);

      this.simTimeoutIds.push(timeoutId);
      
      // Calculate delay for next message based on text length to simulate speaking speed
      delay += Math.max(dialog.text.length * 50, 2000);
    });
  }

  stopSimulation() {
    this.simTimeoutIds.forEach(id => clearTimeout(id));
    this.simTimeoutIds = [];
    this.isSimulating = false;
    this.statusEl.textContent = "Status: Idle";
    this.statusEl.className = "livecall-status";
    this.pulseDot.style.display = 'none';
  }

  stopAll() {
    if (this.isRecording) {
      this.recognition.stop();
    }
    if (this.isSimulating) {
      this.stopSimulation();
    }
  }

  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
}

// Export initialization hook
export const liveCallScanner = new LiveCallScanner();
