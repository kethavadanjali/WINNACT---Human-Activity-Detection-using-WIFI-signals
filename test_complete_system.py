#!/usr/bin/env python
"""
Complete System Test - Activity Recognition
Tests all major components and endpoints
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from activities.models import Activity, PersonActivity, MultiPersonActivity, Environment
from ai_activity_detector import AIActivityClassifier, Keypoint
import json

User = get_user_model()

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name, status, message=""):
    symbol = "✓" if status else "✗"
    color = Colors.GREEN if status else Colors.RED
    print(f"{color}{symbol}{Colors.END} {name}")
    if message:
        print(f"  {Colors.YELLOW}{message}{Colors.END}")

def test_ai_classifier():
    """Test AI classifier with sample keypoints"""
    print(f"\n{Colors.BLUE}=== Testing AI Classifier ==={Colors.END}")
    
    try:
        classifier = AIActivityClassifier()
        print_test("AI Classifier instantiation", True)
    except Exception as e:
        print_test("AI Classifier instantiation", False, str(e))
        return False
    
    # Test standing pose
    standing_keypoints = [
        Keypoint('nose', 320, 100, 0.9),
        Keypoint('leftShoulder', 280, 180, 0.85),
        Keypoint('rightShoulder', 360, 180, 0.85),
        Keypoint('leftHip', 290, 320, 0.8),
        Keypoint('rightHip', 350, 320, 0.8),
        Keypoint('leftKnee', 285, 420, 0.75),
        Keypoint('rightKnee', 355, 420, 0.75),
    ]
    
    try:
        activity, confidence = classifier.classify(standing_keypoints)
        print_test(f"Standing classification", True, f"Result: {activity} ({confidence}%)")
        
        # Check if it's a standing-like activity
        if activity in ['standing', 'sitting', 'walking']:
            print_test("Standing result reasonable", True)
        else:
            print_test("Standing result reasonable", False, f"Expected standing-like, got {activity}")
    except Exception as e:
        print_test("Standing classification", False, str(e))
        return False
    
    # Test sitting pose
    sitting_keypoints = [
        Keypoint('nose', 320, 150, 0.9),
        Keypoint('leftShoulder', 280, 200, 0.85),
        Keypoint('rightShoulder', 360, 200, 0.85),
        Keypoint('leftHip', 285, 260, 0.8),
        Keypoint('rightHip', 355, 260, 0.8),
    ]
    
    try:
        activity, confidence = classifier.classify(sitting_keypoints)
        print_test(f"Sitting classification", True, f"Result: {activity} ({confidence}%)")
    except Exception as e:
        print_test("Sitting classification", False, str(e))
    
    return True

def test_database_models():
    """Test database models and relationships"""
    print(f"\n{Colors.BLUE}=== Testing Database Models ==={Colors.END}")
    
    try:
        # Check if environment exists
        env = Environment.objects.filter(is_active=True).first()
        if env:
            print_test("Active environment exists", True, f"Environment: {env.name}")
        else:
            # Create default environment
            env = Environment.objects.create(
                name="Test Environment",
                description="Created by test script",
                is_active=True
            )
            print_test("Created test environment", True)
    except Exception as e:
        print_test("Environment check/create", False, str(e))
        return False
    
    try:
        # Test MultiPersonActivity creation
        mp = MultiPersonActivity.objects.create(
            environment=env,
        )
        print_test("MultiPersonActivity creation", True, f"ID: {mp.id}")
        
        # Clean up
        mp.delete()
    except Exception as e:
        print_test("MultiPersonActivity creation", False, str(e))
    
    return True

def test_endpoints():
    """Test Django endpoints"""
    print(f"\n{Colors.BLUE}=== Testing Endpoints ==={Colors.END}")
    
    client = Client()
    
    # Test login page loads
    try:
        response = client.get('/users/login/')
        if response.status_code == 200:
            print_test("Login page loads", True)
        else:
            print_test("Login page loads", False, f"Status: {response.status_code}")
    except Exception as e:
        print_test("Login page loads", False, str(e))
    
    # Create test user
    try:
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        if created:
            user.set_password('testpass123')
            user.save()
            print_test("Test user created", True)
        else:
            print_test("Test user exists", True)
    except Exception as e:
        print_test("Test user setup", False, str(e))
        return False
    
    # Login
    try:
        logged_in = client.login(username='testuser', password='testpass123')
        if logged_in:
            print_test("User login", True)
        else:
            print_test("User login", False, "Login failed")
            return False
    except Exception as e:
        print_test("User login", False, str(e))
        return False
    
    # Test real-time page
    try:
        response = client.get('/activities/real-time/')
        if response.status_code == 200:
            print_test("Real-time page loads", True)
        else:
            print_test("Real-time page loads", False, f"Status: {response.status_code}")
    except Exception as e:
        print_test("Real-time page loads", False, str(e))
    
    # Test pose-predict endpoint
    try:
        test_payload = {
            'persons': [{
                'id': 1,
                'keypoints': [
                    {'part': 'nose', 'position': {'x': 320, 'y': 100}, 'score': 0.9},
                    {'part': 'leftShoulder', 'position': {'x': 280, 'y': 180}, 'score': 0.85},
                    {'part': 'rightShoulder', 'position': {'x': 360, 'y': 180}, 'score': 0.85},
                ]
            }]
        }
        
        response = client.post(
            '/activities/pose-predict/',
            data=json.dumps(test_payload),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=client.cookies.get('csrftoken', ''),
        )
        
        if response.status_code == 200:
            data = json.loads(response.content)
            if 'persons' in data and len(data['persons']) > 0:
                person = data['persons'][0]
                print_test("Pose-predict endpoint", True, 
                          f"Activity: {person.get('activity')}, Confidence: {person.get('confidence')}%")
            else:
                print_test("Pose-predict endpoint", False, "No persons in response")
        else:
            print_test("Pose-predict endpoint", False, f"Status: {response.status_code}")
    except Exception as e:
        print_test("Pose-predict endpoint", False, str(e))
    
    # Test get_activities endpoint
    try:
        response = client.get(
            '/activities/get-activities/',
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        if response.status_code == 200:
            data = json.loads(response.content)
            if 'activities' in data:
                print_test("Get activities endpoint", True, f"Retrieved {len(data['activities'])} activities")
            else:
                print_test("Get activities endpoint", False, "No activities key in response")
        else:
            print_test("Get activities endpoint", False, f"Status: {response.status_code}")
    except Exception as e:
        print_test("Get activities endpoint", False, str(e))
    
    return True

def test_admin_access():
    """Test admin dashboard access control"""
    print(f"\n{Colors.BLUE}=== Testing Admin Access Control ==={Colors.END}")
    
    client = Client()
    
    # Test regular user cannot access admin panel
    try:
        user = User.objects.get(username='testuser')
        user.is_superuser = False
        user.save()
        
        client.login(username='testuser', password='testpass123')
        response = client.get('/admin-panel/')
        
        if response.status_code == 302:  # Redirect
            print_test("Regular user blocked from admin panel", True)
        else:
            print_test("Regular user blocked from admin panel", False, 
                      f"Should redirect, got {response.status_code}")
    except Exception as e:
        print_test("Regular user admin access test", False, str(e))
    
    # Test superuser can access admin panel
    try:
        superuser, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'is_superuser': True, 'is_staff': True}
        )
        if created:
            superuser.set_password('admin123')
            superuser.save()
        
        client.login(username='admin', password='admin123')
        response = client.get('/admin-panel/')
        
        if response.status_code == 200:
            print_test("Superuser can access admin panel", True)
        else:
            print_test("Superuser can access admin panel", False, f"Status: {response.status_code}")
    except Exception as e:
        print_test("Superuser admin access test", False, str(e))
    
    return True

def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}  Activity Recognition System - Complete Test Suite{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    all_passed = True
    
    # Run test suites
    all_passed &= test_ai_classifier()
    all_passed &= test_database_models()
    all_passed &= test_endpoints()
    all_passed &= test_admin_access()
    
    # Final summary
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    if all_passed:
        print(f"{Colors.GREEN}✓ All tests completed successfully!{Colors.END}")
    else:
        print(f"{Colors.RED}✗ Some tests failed. Please review the output above.{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    return all_passed

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
