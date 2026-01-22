#!/usr/bin/env python3
"""
Comprehensive Testing Script for CyberSentinel AI
Run from project root directory
"""

import sys
import os
import requests
import json
import time
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

BASE_URL = "http://127.0.0.1:8000/api"
test_results = []

def log_test(name, passed, details=""):
    """Log test result"""
    status = "[PASS]" if passed else "[FAIL]"
    result = {
        "name": name,
        "status": status,
        "passed": passed,
        "details": details
    }
    test_results.append(result)
    print(f"{status} - {name}")
    if details:
        print(f"   {details}")

def test_backend_connection():
    """Test if backend is accessible"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=3)
        if response.status_code == 200:
            log_test("Backend Connection", True, f"Status: {response.status_code}")
            return True
        else:
            log_test("Backend Connection", False, f"Status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        log_test("Backend Connection", False, "Backend not running. Start with: uvicorn server:app --reload --port 8000")
        return False
    except Exception as e:
        log_test("Backend Connection", False, f"Error: {str(e)}")
        return False

def test_url_endpoint():
    """Test URL analysis endpoint"""
    test_urls = [
        "http://paypal-security-verify.tk",
        "https://www.paypal.com"
    ]
    
    passed = 0
    for url in test_urls:
        try:
            response = requests.post(
                f"{BASE_URL}/analyze/url",
                json={"url": url, "mode": "url"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                verdict = data.get("verdict", "UNKNOWN")
                log_test(f"URL Analysis: {url[:40]}", True, f"Verdict: {verdict}")
                passed += 1
            else:
                log_test(f"URL Analysis: {url[:40]}", False, f"Status: {response.status_code}")
        except Exception as e:
            log_test(f"URL Analysis: {url[:40]}", False, f"Error: {str(e)}")
        time.sleep(0.5)
    
    return passed == len(test_urls)

def test_message_endpoint():
    """Test message analysis endpoint"""
    test_message = "Urgent: Your account will be suspended. Verify now: http://paypal-verify.tk"
    
    try:
        response = requests.post(
            f"{BASE_URL}/analyze/message",
            json={"content": test_message, "mode": "general"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            verdict = data.get("verdict", "UNKNOWN")
            log_test("Message Analysis", True, f"Verdict: {verdict}")
            return True
        else:
            log_test("Message Analysis", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        log_test("Message Analysis", False, f"Error: {str(e)}")
        return False

def test_stats_endpoint():
    """Test statistics endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/stats", timeout=5)
        if response.status_code == 200:
            data = response.json()
            total = data.get('total_messages_analyzed', 0)
            log_test("Statistics Endpoint", True, f"Total analyses: {total}")
            return True
        else:
            log_test("Statistics Endpoint", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        log_test("Statistics Endpoint", False, f"Error: {str(e)}")
        return False

def test_image_endpoint():
    """Test image analysis endpoint"""
    # Create simple test image data (minimal PNG)
    import base64
    # Minimal 1x1 PNG in base64
    minimal_png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    
    try:
        response = requests.post(
            f"{BASE_URL}/analyze/image",
            json={"image_base64": f"data:image/png;base64,{minimal_png}", "url": ""},
            timeout=15
        )
        if response.status_code == 200:
            data = response.json()
            verdict = data.get("verdict", "UNKNOWN")
            log_test("Image Analysis (OCR)", True, f"Verdict: {verdict}")
            return True
        else:
            log_test("Image Analysis (OCR)", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        log_test("Image Analysis (OCR)", False, f"Error: {str(e)}")
        return False

def test_qr_endpoint():
    """Test QR code analysis endpoint"""
    import base64
    minimal_png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    
    try:
        response = requests.post(
            f"{BASE_URL}/analyze/qr",
            json={"image_base64": f"data:image/png;base64,{minimal_png}", "url": ""},
            timeout=15
        )
        if response.status_code == 200:
            data = response.json()
            verdict = data.get("verdict", "UNKNOWN")
            log_test("QR Code Analysis", True, f"Verdict: {verdict}")
            return True
        else:
            log_test("QR Code Analysis", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        log_test("QR Code Analysis", False, f"Error: {str(e)}")
        return False

def check_backend_engines():
    """Check if backend engines can be imported"""
    try:
        from engines.ocr_image_engine import analyze as ocr_analyze
        log_test("OCR Engine Import", True)
        ocr_ok = True
    except Exception as e:
        log_test("OCR Engine Import", False, f"Error: {str(e)}")
        ocr_ok = False
    
    try:
        from engines.qr_code_engine import analyze as qr_analyze
        log_test("QR Engine Import", True)
        qr_ok = True
    except Exception as e:
        log_test("QR Engine Import", False, f"Error: {str(e)}")
        qr_ok = False
    
    return ocr_ok and qr_ok

def main():
    """Run all tests"""
    print("=" * 70)
    print("CyberSentinel AI - Comprehensive Testing")
    print("=" * 70)
    print()
    
    # Check backend engines
    print("Checking Backend Engines...")
    print("-" * 70)
    check_backend_engines()
    print()
    
    # Test backend connection
    print("Testing Backend API...")
    print("-" * 70)
    if not test_backend_connection():
        print("\n[WARNING] Backend is not running!")
        print("   To start the backend:")
        print("   cd backend")
        print("   uvicorn server:app --reload --port 8000")
        print()
        print("Skipping API tests...")
    else:
        print()
        test_url_endpoint()
        time.sleep(0.5)
        test_message_endpoint()
        time.sleep(0.5)
        test_stats_endpoint()
        time.sleep(0.5)
        test_image_endpoint()
        time.sleep(0.5)
        test_qr_endpoint()
    
    # Summary
    print()
    print("=" * 70)
    print("Test Results Summary")
    print("=" * 70)
    
    passed = sum(1 for r in test_results if r["passed"])
    total = len(test_results)
    
    for result in test_results:
        print(f"{result['status']} - {result['name']}")
        if result['details']:
            print(f"   {result['details']}")
    
    print()
    print(f"Total: {passed}/{total} tests passed ({passed*100//total if total > 0 else 0}%)")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
    else:
        print(f"\n[WARNING] {total - passed} test(s) failed")
    
    # Save results
    with open("test_results.json", "w") as f:
        json.dump(test_results, f, indent=2)
    print("\n[INFO] Results saved to test_results.json")

if __name__ == "__main__":
    main()
