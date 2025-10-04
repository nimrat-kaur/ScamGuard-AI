"""
ScamGuard Core Detection Engine
Fixed implementation with Gemini AI
"""

import os
from dotenv import load_dotenv
from typing import List, Dict
import json
import re

load_dotenv()

try:
    from google import genai
except ImportError:
    print("Warning: google-genai not installed. Using rule-based detection only.")

class ScamDetector:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.ai_enabled = False
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
                self.model = "gemini-2.5-flash"
                self.ai_enabled = True
                print("AI detection enabled with Gemini")
            except Exception as e:
                print(f"Failed to initialize Gemini client: {e}")
                self.ai_enabled = False
        else:
            print("GEMINI_API_KEY not found. Using rule-based detection only.")
        
        self.scam_keywords = [
            "urgent", "verify", "suspended", "won", "prize", "click here", 
            "login immediately", "reactivate", "deactivated", "loan", 
            "grant approved", "OTP", "password", "bank account", "threat",
            "blocked", "restricted", "lucky draw", "reward", "pre-approved",
            "zero documents", "instant loan", "credit check", "Aadhar",
            "RBI", "KYC", "police case", "pay ₹", "secure your funds", "fake"
        ]
        
        self.legitimate_indicators = [
            "order shipped", "delivered by", "package dispatched", "bill is due",
            "payment received", "successfully updated", "confirmed", "scheduled",
            "power cut", "gas cylinder", "broadband bill", "summer collection"
        ]
    
    def detect(self, message: str) -> Dict:
        if not message or not isinstance(message, str):
            return self._create_result("Invalid", 0.0, "Invalid message", "Error")
        
        # Try AI detection first if enabled
        if self.ai_enabled:
            try:
                ai_result = self._ai_detect(message)
                if ai_result:
                    return ai_result
            except Exception as e:
                print(f"AI detection failed: {e}")
        
        # Fall back to rule-based detection
        return self._rule_based_detect(message)
    
    def detect_batch(self, messages: List[str]) -> List[Dict]:
        return [self.detect(message) for message in messages]
    
    def _ai_detect(self, message: str) -> Dict:
        prompt = f"""
        You are an AI Scam Detection System. Analyze provided message for potential scams. 
        Return your analysis in JSON format:
        {{
            "label": "Scam" or "Not Scam",
            "confidence": 0.85,
            "reason": "Brief explanation of your analysis",
            "scam_type": "Phishing/Urgency/Reward/FakeAuthority/LoanScam/OTPFraud/Legitimate"
        }}
        
        Message to analyze: "{message}"
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            
            result = self._extract_json(response.text)
            
            if result and "label" in result:
                label = "Scam" if "scam" in result["label"].lower() else "Not Scam"
                confidence = max(0.0, min(1.0, float(result.get("confidence", 0.5))))
                scam_type = result.get("scam_type", "Unknown")
                reason = result.get("reason", "AI analysis completed")
                
                return self._create_result(label, confidence, reason, scam_type)
        except Exception as e:
            print(f"AI detection error: {e}")
        
        return None
    
    def _rule_based_detect(self, message: str) -> Dict:
        message_lower = message.lower()
        
        scam_indicators = [kw for kw in self.scam_keywords if kw in message_lower]
        legit_indicators = [kw for kw in self.legitimate_indicators if kw in message_lower]
        
        scam_score = len(scam_indicators)
        legit_score = len(legit_indicators)
        
        if scam_score >= 2 and scam_score > legit_score:
            confidence = min(0.3 + (scam_score * 0.15), 0.9)
            scam_type = self._classify_scam_type(scam_indicators)
            reason = f"Detected {scam_score} scam indicators"
            label = "Scam"
        else:
            confidence = max(0.6, 0.8 - (scam_score * 0.1))
            scam_type = "Legitimate"
            reason = f"Legitimate communication with {legit_score} positive indicators"
            label = "Not Scam"
        
        return self._create_result(label, confidence, reason, scam_type)
    
    def _classify_scam_type(self, indicators: List[str]) -> str:
        indicator_text = " ".join(indicators).lower()
        
        if any(word in indicator_text for word in ["otp", "password", "verify"]):
            return "OTP Fraud"
        elif any(word in indicator_text for word in ["urgent", "immediately", "now"]):
            return "Urgency"
        elif any(word in indicator_text for word in ["won", "prize", "reward", "lucky"]):
            return "Reward Manipulation"
        elif any(word in indicator_text for word in ["loan", "credit"]):
            return "Loan Scam"
        elif any(word in indicator_text for word in ["rbi", "government", "kyc"]):
            return "Fake Authority"
        elif any(word in indicator_text for word in ["suspended", "blocked", "restricted"]):
            return "Account Suspension"
        else:
            return "Suspicious Activity"
    
    def _extract_json(self, text: str) -> Dict:
        try:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                return json.loads(match.group())
            return {}
        except:
            return {}
    
    def _create_result(self, label: str, confidence: float, reason: str, scam_type: str) -> Dict:
        return {
            "label": label,
            "confidence": round(confidence, 3),
            "reason": reason,
            "scam_type": scam_type
        }


# Initialize detector instance
detector = ScamDetector()
detect = detector.detect
detect_batch = detector.detect_batch