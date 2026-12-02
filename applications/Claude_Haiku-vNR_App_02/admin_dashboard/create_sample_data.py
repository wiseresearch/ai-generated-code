"""
Management command to create sample data for testing
Usage: python manage.py shell < create_sample_data.py
Or: python manage.py create_sample_data
"""

from django.contrib.auth.models import User
from dashboard.models import ServerUser, SystemLog
import logging

logger = logging.getLogger(__name__)


def create_sample_users():
    """Create sample users for testing"""
    sample_users = [
        {'username': 'john_doe', 'email': 'john@example.com', 'first_name': 'John', 'last_name': 'Doe'},
        {'username': 'jane_smith', 'email': 'jane@example.com', 'first_name': 'Jane', 'last_name': 'Smith'},
        {'username': 'bob_johnson', 'email': 'bob@example.com', 'first_name': 'Bob', 'last_name': 'Johnson'},
        {'username': 'alice_brown', 'email': 'alice@example.com', 'first_name': 'Alice', 'last_name': 'Brown'},
        {'username': 'charlie_white', 'email': 'charlie@example.com', 'first_name': 'Charlie', 'last_name': 'White'},
    ]

    for user_data in sample_users:
        if not User.objects.filter(username=user_data['username']).exists():
            user = User.objects.create_user(
                username=user_data['username'],
                email=user_data['email'],
                password='TestPassword123!',
                first_name=user_data.get('first_name', ''),
                last_name=user_data.get('last_name', '')
            )
            ServerUser.objects.create(
                user=user,
                department='IT'
            )
            print(f"✓ User created: {user_data['username']}")
        else:
            print(f"✗ User already exists: {user_data['username']}")


def create_sample_logs():
    """Create sample system logs for testing"""
    sample_logs = [
        {'level': 'INFO', 'component': 'Authentication', 'message': 'User login successful'},
        {'level': 'WARNING', 'component': 'Database', 'message': 'Database connection timeout'},
        {'level': 'ERROR', 'component': 'API', 'message': 'API request failed'},
        {'level': 'DEBUG', 'component': 'System', 'message': 'Debug information'},
        {'level': 'CRITICAL', 'component': 'Security', 'message': 'Critical security issue detected'},
    ]

    for log_data in sample_logs:
        log = SystemLog.objects.create(
            level=log_data['level'],
            component=log_data['component'],
            message=log_data['message']
        )
        print(f"✓ Log created: {log_data['component']} - {log_data['level']}")


if __name__ == '__main__':
    print("Creating sample data...")
    print("\n--- Creating Users ---")
    create_sample_users()
    print("\n--- Creating System Logs ---")
    create_sample_logs()
    print("\n✓ Sample data created successfully!")
