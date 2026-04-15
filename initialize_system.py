#!/usr/bin/env python
"""
System Initialization Script
Run this to set up default data and ensure system is ready
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from activities.models import Environment
from users.models import CustomUser
from django.utils import timezone

def init_environments():
    """Create default environments if none exist"""
    print("Initializing environments...")
    
    env_count = Environment.objects.count()
    if env_count == 0:
        # Create default environment
        env = Environment.objects.create(
            name='Default Environment',
            description='Default monitoring environment for live detection',
            is_active=True,
            location='Main Office'
        )
        print(f"  ✓ Created default environment: {env.name}")
    else:
        # Ensure at least one is active
        active_count = Environment.objects.filter(is_active=True).count()
        if active_count == 0:
            env = Environment.objects.first()
            env.is_active = True
            env.save()
            print(f"  ✓ Activated environment: {env.name}")
        else:
            print(f"  ✓ Environments already configured ({env_count} total, {active_count} active)")

def check_users():
    """Check user configuration"""
    print("\nChecking users...")
    
    total_users = CustomUser.objects.count()
    superusers = CustomUser.objects.filter(is_superuser=True).count()
    regular_users = total_users - superusers
    
    print(f"  ✓ Total users: {total_users}")
    print(f"  ✓ Superusers: {superusers}")
    print(f"  ✓ Regular users: {regular_users}")
    
    if superusers == 0:
        print("\n  ⚠️  WARNING: No superuser found!")
        print("     Run: python manage.py createsuperuser")
    
    if regular_users == 0:
        print("\n  ⚠️  INFO: No regular users yet")
        print("     Regular users can be created via signup or admin panel")

def check_activities():
    """Check activity records"""
    print("\nChecking activity records...")
    
    from activities.models import Activity, PersonActivity
    
    legacy_count = Activity.objects.count()
    pose_count = PersonActivity.objects.count()
    total = legacy_count + pose_count
    
    print(f"  ✓ Total activities: {total}")
    print(f"    - Legacy (image-based): {legacy_count}")
    print(f"    - Pose-based (live): {pose_count}")
    
    if total == 0:
        print("\n  ℹ️  No activities yet - start real-time monitoring to generate data")

def check_system_status():
    """Check overall system status"""
    print("\nSystem Status Check...")
    
    # Check if AI detector can be loaded
    try:
        from ai_activity_detector import AIActivityClassifier
        classifier = AIActivityClassifier()
        print("  ✓ AI Activity Classifier loaded successfully")
    except Exception as e:
        print(f"  ✗ AI Classifier error: {e}")
    
    # Check database connectivity
    try:
        Environment.objects.count()
        print("  ✓ Database connection working")
    except Exception as e:
        print(f"  ✗ Database error: {e}")

def main():
    """Main initialization function"""
    print("="*60)
    print("  Activity Recognition System - Initialization")
    print("="*60)
    
    try:
        init_environments()
        check_users()
        check_activities()
        check_system_status()
        
        print("\n" + "="*60)
        print("  ✓ System initialization complete!")
        print("="*60)
        print("\nNext steps:")
        print("  1. Ensure superuser exists: python manage.py createsuperuser")
        print("  2. Run server: python manage.py runserver")
        print("  3. Login and go to Real-time Monitoring")
        print("  4. Click 'Start Camera' to begin activity detection")
        print("\n")
        
    except Exception as e:
        print(f"\n✗ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
