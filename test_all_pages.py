"""
Comprehensive test for all user-facing pages
"""
import os
import django
import sys

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ActivityRecognitionSystem.settings')
django.setup()

from django.test import Client, RequestFactory
from django.contrib.auth import get_user_model
from activities.models import Activity, PersonActivity, Environment
from django.utils import timezone
import json

User = get_user_model()

def test_all_pages():
    """Test all major pages work correctly"""
    print("\n" + "="*70)
    print("🔍 TESTING ALL PAGES - COMPREHENSIVE CHECK")
    print("="*70 + "\n")
    
    # Create test client
    client = Client()
    
    # Get or create test user
    user, created = User.objects.get_or_create(
        username='create',
        defaults={'email': 'create@test.com'}
    )
    if created:
        user.set_password('testpass123')
        user.save()
        print(f"✅ Created test user: {user.username}")
    else:
        print(f"✅ Using existing user: {user.username}")
    
    # Login
    login_success = client.login(username='create', password='testpass123')
    print(f"✅ Login successful: {login_success}\n")
    
    if not login_success:
        print("❌ Cannot proceed without login")
        return
    
    # Test 1: User Dashboard
    print("TEST 1: User Dashboard")
    print("-" * 50)
    response = client.get('/dashboard/')
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content)} bytes")
    
    # Check if activities are displayed
    legacy_count = Activity.objects.filter(user=user).count()
    pose_count = PersonActivity.objects.filter(user=user).count()
    total = legacy_count + pose_count
    print(f"Activities in DB for user '{user.username}':")
    print(f"  - Legacy Activities: {legacy_count}")
    print(f"  - Pose Activities: {pose_count}")
    print(f"  - TOTAL: {total}")
    
    # Check page content
    content = response.content.decode('utf-8')
    if str(total) in content:
        print(f"✅ Total activities ({total}) displayed correctly")
    else:
        print(f"⚠️  Total activities not found in page")
        # Check what's actually displayed
        if 'Total Activities' in content:
            import re
            match = re.search(r'Total Activities.*?<h3[^>]*>(\d+)', content, re.DOTALL)
            if match:
                displayed = match.group(1)
                print(f"   Page shows: {displayed} (Expected: {total})")
    
    print(f"{'✅ PASSED' if response.status_code == 200 else '❌ FAILED'}\n")
    
    # Test 2: Real-time Monitoring
    print("TEST 2: Real-time Monitoring Page")
    print("-" * 50)
    response = client.get('/activities/real-time/')
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content)} bytes")
    print(f"{'✅ PASSED' if response.status_code == 200 else '❌ FAILED'}\n")
    
    # Test 3: Activity History
    print("TEST 3: Activity History")
    print("-" * 50)
    response = client.get('/activities/history/')
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content)} bytes")
    
    # Check if activities appear
    content = response.content.decode('utf-8')
    if total > 0 and ('Sleeping' in content or 'Standing' in content or 'Unusual' in content):
        print(f"✅ Activities visible in history")
    elif total == 0:
        print(f"⚠️  No activities to display (database empty)")
    else:
        print(f"⚠️  Activities not visible (might be pagination issue)")
    
    print(f"{'✅ PASSED' if response.status_code == 200 else '❌ FAILED'}\n")
    
    # Test 4: Multi-Person View
    print("TEST 4: Multi-Person Activity Monitoring")
    print("-" * 50)
    response = client.get('/activities/multi-person/')
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content)} bytes")
    env_count = Environment.objects.count()
    print(f"Environments in system: {env_count}")
    print(f"{'✅ PASSED' if response.status_code == 200 else '❌ FAILED'}\n")
    
    # Test 5: Activity Feed API
    print("TEST 5: Activity Feed API")
    print("-" * 50)
    response = client.get('/activities/api/activities/')
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.content)
        print(f"Activities returned: {len(data)}")
        if len(data) > 0:
            print(f"Latest activity: {data[0].get('activity_type', 'N/A')} "
                  f"(Confidence: {data[0].get('confidence', 'N/A')}%)")
            print(f"Source: {data[0].get('source', 'N/A')}")
        print("✅ PASSED")
    else:
        print("❌ FAILED")
    print()
    
    # Test 6: Distribution API
    print("TEST 6: Activity Distribution API")
    print("-" * 50)
    response = client.get('/activities/api/distribution/')
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.content)
        print(f"Activity types tracked: {len(data)}")
        for item in data:
            print(f"  - {item['activity_type']}: {item['count']} occurrences")
        print("✅ PASSED")
    else:
        print("❌ FAILED")
    print()
    
    # Test 7: Pose Prediction Endpoint
    print("TEST 7: Pose Prediction Endpoint")
    print("-" * 50)
    test_pose = {
        'persons': [{
            'keypoints': {
                'nose': {'x': 0.5, 'y': 0.2, 'score': 0.9},
                'leftEye': {'x': 0.45, 'y': 0.18, 'score': 0.9},
                'rightEye': {'x': 0.55, 'y': 0.18, 'score': 0.9},
                'leftShoulder': {'x': 0.4, 'y': 0.35, 'score': 0.9},
                'rightShoulder': {'x': 0.6, 'y': 0.35, 'score': 0.9},
                'leftElbow': {'x': 0.35, 'y': 0.5, 'score': 0.9},
                'rightElbow': {'x': 0.65, 'y': 0.5, 'score': 0.9},
                'leftWrist': {'x': 0.3, 'y': 0.65, 'score': 0.9},
                'rightWrist': {'x': 0.7, 'y': 0.65, 'score': 0.9},
                'leftHip': {'x': 0.42, 'y': 0.55, 'score': 0.9},
                'rightHip': {'x': 0.58, 'y': 0.55, 'score': 0.9},
                'leftKnee': {'x': 0.4, 'y': 0.75, 'score': 0.9},
                'rightKnee': {'x': 0.6, 'y': 0.75, 'score': 0.9},
                'leftAnkle': {'x': 0.4, 'y': 0.95, 'score': 0.9},
                'rightAnkle': {'x': 0.6, 'y': 0.95, 'score': 0.9},
            }
        }]
    }
    
    response = client.post(
        '/activities/api/pose_predict/',
        data=json.dumps(test_pose),
        content_type='application/json'
    )
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.content)
        if 'predictions' in data and len(data['predictions']) > 0:
            pred = data['predictions'][0]
            print(f"Predicted activity: {pred.get('activity', 'N/A')}")
            print(f"Confidence: {pred.get('confidence', 'N/A')}%")
            print(f"Stabilized: {pred.get('stabilized', False)}")
            print("✅ PASSED")
        else:
            print("⚠️  No predictions returned")
            print(f"Response: {data}")
    else:
        print("❌ FAILED")
    print()
    
    # Test 8: Notifications Page
    print("TEST 8: Notifications Page")
    print("-" * 50)
    response = client.get('/notifications/')
    print(f"Status Code: {response.status_code}")
    print(f"Page Size: {len(response.content)} bytes")
    notif_count = user.notifications.count() if hasattr(user, 'notifications') else 0
    print(f"User notifications: {notif_count}")
    print(f"{'✅ PASSED' if response.status_code == 200 else '❌ FAILED'}\n")
    
    # Summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    print(f"Database Status:")
    print(f"  - Total Users: {User.objects.count()}")
    print(f"  - Legacy Activities: {Activity.objects.count()}")
    print(f"  - Pose Activities: {PersonActivity.objects.count()}")
    print(f"  - TOTAL ACTIVITIES: {Activity.objects.count() + PersonActivity.objects.count()}")
    print(f"  - Environments: {Environment.objects.count()}")
    print()
    print(f"User '{user.username}' Status:")
    print(f"  - Legacy Activities: {legacy_count}")
    print(f"  - Pose Activities: {pose_count}")
    print(f"  - TOTAL: {total}")
    print("="*70 + "\n")

if __name__ == '__main__':
    test_all_pages()
