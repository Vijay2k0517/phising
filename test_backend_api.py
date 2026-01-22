#!/usr/bin/env python3
"""
Manual Backend API Testing Script
Tests all endpoints and features
"""

import requests
import json
import base64
import time
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

BASE_URL = "http://127.0.0.1:8000/api"
WS_URL = "ws://127.0.0.1:8000"

def print_test(name, status, details=""):
    """Print test result"""
    status_icon = "✅" if status else "❌"
    print(f"{status_icon} {name}")
    if details:
        print(f"   {details}")

def test_health_check():
    """Test health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print_test("Health Check", True, f"Status: {response.json()}")
            return True
        else:
            print_test("Health Check", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_test("Health Check", False, f"Error: {e}")
        return False

def test_url_analysis():
    """Test URL analysis endpoint"""
    test_cases = [
        ("http://paypal-security-verify.tk", "PHISHING"),
        ("https://www.paypal.com", "SAFE"),
        ("http://bit.ly/suspicious-link", "SUSPICIOUS"),
    ]
    
    results = []
    for url, expected_type in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/analyze/url",
                json={"url": url, "mode": "url"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                verdict = data.get("verdict", "UNKNOWN")
                confidence = data.get("confidence", 0)
                print_test(
                    f"URL Analysis: {url[:30]}...",
                    True,
                    f"Verdict: {verdict}, Confidence: {confidence}%"
                )
                results.append(True)
            else:
                print_test(f"URL Analysis: {url[:30]}...", False, f"Status: {response.status_code}")
                results.append(False)
        except Exception as e:
            print_test(f"URL Analysis: {url[:30]}...", False, f"Error: {e}")
            results.append(False)
        time.sleep(0.5)  # Rate limiting
    
    return all(results)

def test_message_analysis():
    """Test message analysis endpoint"""
    test_messages = [
        ("Urgent: Your account will be suspended. Verify now: http://paypal-verify.tk", "PHISHING"),
        ("Your order #12345 has been shipped. Track at https://amazon.com/track", "SAFE"),
    ]
    
    results = []
    for message, expected_type in test_messages:
        try:
            response = requests.post(
                f"{BASE_URL}/analyze/message",
                json={"content": message, "mode": "general"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                verdict = data.get("verdict", "UNKNOWN")
                print_test(
                    f"Message Analysis: {message[:40]}...",
                    True,
                    f"Verdict: {verdict}"
                )
                results.append(True)
            else:
                print_test(f"Message Analysis", False, f"Status: {response.status_code}")
                results.append(False)
        except Exception as e:
            print_test(f"Message Analysis", False, f"Error: {e}")
            results.append(False)
        time.sleep(0.5)
    
    return all(results)

def create_test_image(text="Test Phishing Message"):
    """Create a test image with text"""
    img = Image.new('RGB', (400, 200), color='white')
    draw = ImageDraw.Draw(img)
    # Simple text drawing
    draw.text((10, 10), text, fill='black')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

def test_image_analysis():
    """Test image/OCR analysis endpoint"""
    try:
        # Create test image
        image_b64 = create_test_image("Urgent: Verify your account now!")
        
        response = requests.post(
            f"{BASE_URL}/analyze/image",
            json={"image_base64": f"data:image/png;base64,{image_b64}", "url": ""},
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            verdict = data.get("verdict", "UNKNOWN")
            print_test("Image Analysis (OCR)", True, f"Verdict: {verdict}")
            return True
        else:
            print_test("Image Analysis (OCR)", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("Image Analysis (OCR)", False, f"Error: {e}")
        return False

def test_qr_analysis():
    """Test QR code analysis endpoint"""
    try:
        # Create test image (simulating QR code)
        image_b64 = create_test_image("QR_CODE_PLACEHOLDER")
        
        response = requests.post(
            f"{BASE_URL}/analyze/qr",
            json={"image_base64": f"data:image/png;base64,{image_b64}", "url": ""},
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            verdict = data.get("verdict", "UNKNOWN")
            print_test("QR Code Analysis", True, f"Verdict: {verdict}")
            return True
        else:
            print_test("QR Code Analysis", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("QR Code Analysis", False, f"Error: {e}")
        return False

def test_stats():
    """Test statistics endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/stats", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_test("Statistics", True, f"Total: {data.get('total_messages_analyzed', 0)}")
            return True
        else:
            print_test("Statistics", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("Statistics", False, f"Error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 CyberSentinel AI - Backend API Testing")
    print("=" * 60)
    print()
    
    # Check if backend is running
    print("Checking backend connection...")
    if not test_health_check():
        print("\n❌ Backend is not running or not accessible!")
        print("   Please start the backend server:")
        print("   cd backend && uvicorn server:app --reload --port 8000")
        return
    
    print("\n" + "=" * 60)
    print("Running API Tests...")
    print("=" * 60)
    print()
    
    results = {
        "Health Check": test_health_check(),
        "URL Analysis": test_url_analysis(),
        "Message Analysis": test_message_analysis(),
        "Image Analysis (OCR)": test_image_analysis(),
        "QR Code Analysis": test_qr_analysis(),
        "Statistics": test_stats(),
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")

if __name__ == "__main__":
    main()
