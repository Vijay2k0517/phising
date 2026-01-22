#!/usr/bin/env python
"""
Test script for upgraded backend
Tests all 4 new engines and full endpoint
"""

import requests
import json
import asyncio
import sys

BASE_URL = "http://127.0.0.1:8000"

async def test_backend():
    print("\n" + "="*80)
    print("CYBERSENTINEL BACKEND UPGRADE - TEST SUITE")
    print("="*80 + "\n")
    
    # Test cases
    test_cases = [
        {
            "name": "🔴 URL Shortener (Hard Rule)",
            "payload": {
                "text": "Verify your account now",
                "url": "https://bit.ly/verify-account-123"
            },
            "expected": "PHISHING",
            "min_score": 0.80
        },
        {
            "name": "🔴 Demo Portal with OTP",
            "payload": {
                "text": "Your OTP for DemoApp is 449821. Valid for 5 minutes. Verify here: https://www.demo-serviceportal.com/user/preview?id=20491",
                "url": "https://www.demo-serviceportal.com/user/preview?id=20491"
            },
            "expected": "PHISHING",
            "min_score": 0.70
        },
        {
            "name": "🔴 Safehazard Demo Detection",
            "payload": {
                "text": "Security alert detected. Review immediately.",
                "url": "https://www.safehazard-detection-system-demo.com/alert?id=HZR10293"
            },
            "expected": "PHISHING",
            "min_score": 0.65
        },
        {
            "name": "🔴 IP-Based URL",
            "payload": {
                "text": "Click to verify",
                "url": "http://192.168.1.1/verify"
            },
            "expected": "PHISHING",
            "min_score": 0.80
        },
        {
            "name": "🟢 Legitimate PayPal URL",
            "payload": {
                "text": "Sign into your account",
                "url": "https://www.paypal.com/signin"
            },
            "expected": "SAFE",
            "max_score": 0.30
        },
        {
            "name": "🟢 Legitimate Amazon URL",
            "payload": {
                "text": "Welcome to Amazon. View your orders.",
                "url": "https://www.amazon.com"
            },
            "expected": "SAFE",
            "max_score": 0.30
        },
        {
            "name": "🟡 Suspicious - Mixed Indicators",
            "payload": {
                "text": "Your account needs verification. Update billing info urgently.",
                "url": "https://verify-account-update.xyz"
            },
            "expected": "SUSPICIOUS",
            "min_score": 0.30,
            "max_score": 0.65
        },
        {
            "name": "🔴 Phishing Keywords Clustering",
            "payload": {
                "text": "URGENT: Your account has been suspended. Verify your OTP immediately or face termination. Click now to prevent account closure.",
                "url": ""
            },
            "expected": "PHISHING",
            "min_score": 0.65
        },
        {
            "name": "🔴 Financial Fraud + Urgency",
            "payload": {
                "text": "You won $1,000,000 lottery prize! Claim your reward now. Limited time offer. Wire transfer fee required.",
                "url": "https://claim-lottery-prize.tk"
            },
            "expected": "PHISHING",
            "min_score": 0.75
        },
        {
            "name": "🔴 Tech Support Scam Pattern",
            "payload": {
                "text": "Your system has been infected with malware. Microsoft security alert. Download antivirus now.",
                "url": "https://security-alert-download.click"
            },
            "expected": "PHISHING",
            "min_score": 0.60
        },
    ]
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[TEST {i}/{len(test_cases)}] {test['name']}")
        print(f"  Text: {test['payload']['text'][:60]}...")
        print(f"  URL:  {test['payload']['url'][:60] if test['payload']['url'] else '(none)'}...")
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/analyze/url",
                json=test['payload'],
                timeout=30
            )
            result = response.json()
            
            verdict = result.get("verdict", "UNKNOWN")
            confidence = result.get("confidence", 0)
            attack_score = result.get("attack_score", 0)
            reasoning = result.get("reasoning", "")[:80]
            
            print(f"  ✓ Response received")
            print(f"    Verdict: {verdict} ({confidence:.1%} confidence)")
            print(f"    Attack Score: {attack_score:.2f}")
            print(f"    Reasoning: {reasoning}...")
            
            # Validate against expectations
            success = True
            if verdict != test["expected"]:
                print(f"  ✗ FAILED: Expected {test['expected']}, got {verdict}")
                success = False
            if "min_score" in test and attack_score < test["min_score"]:
                print(f"  ✗ FAILED: Expected min score {test['min_score']}, got {attack_score:.2f}")
                success = False
            if "max_score" in test and attack_score > test["max_score"]:
                print(f"  ✗ FAILED: Expected max score {test['max_score']}, got {attack_score:.2f}")
                success = False
            
            if success:
                print(f"  ✅ PASSED")
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f"  ✗ ERROR: {str(e)}")
            failed += 1
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests:  {len(test_cases)}")
    print(f"Passed:       {passed} ✅")
    print(f"Failed:       {failed} ✗")
    print(f"Success Rate: {(passed/len(test_cases)*100):.1f}%")
    print("="*80 + "\n")
    
    return failed == 0

if __name__ == "__main__":
    try:
        success = asyncio.run(test_backend())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"Test suite error: {e}")
        sys.exit(1)
