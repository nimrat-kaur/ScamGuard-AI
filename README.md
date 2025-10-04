# ScamGuard AI - Scam Detection System
---

## Overview
ScamGuard AI is an intelligent scam detection system powered by Google Gemini AI. It analyzes text messages and classifies them into scam or safe categories with confidence scoring. The system combines AI-based detection with a rule-based fallback for reliability. It provides both a web interface (Streamlit) and a command-line interface (CLI).

---

## Features
- AI-Powered Detection using Google Gemini  
- Rule-Based Fallback when AI is unavailable  
- Real-time Analysis for single or batch messages  
- Multiple Interfaces: Streamlit Web App and CLI  
- Confidence Scoring (0-100%)  
- Scam Type Classification:  
  - Phishing (fake login pages)  
  - Urgency Scams (false time pressure)  
  - Reward Scams (fake prizes/lotteries)  
  - OTP Fraud (unauthorized verification requests)  
  - Fake Authority (impersonating officials)  
  - Loan Scams (unsolicited loan offers)  
  - Account Suspension (fake account threats)  

---

## Quick Start

### Installation & Setup
```bash
# 1. Create virtual environment
python -m venv scamguard_env

# 2. Activate environment
# Windows:
scamguard_env\Scripts\activate
# Mac/Linux:
source scamguard_env/bin/activate

# 3. Install dependencies
pip install google-genai==0.3.0 python-dotenv==1.0.0 streamlit==1.50.0 tqdm==4.66.1 numpy==2.3.3

# 4. Create environment file
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
