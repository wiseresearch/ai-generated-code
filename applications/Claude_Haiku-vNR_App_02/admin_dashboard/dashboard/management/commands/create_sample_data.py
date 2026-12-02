"""
Management command to create sample data
Usage: python manage.py create_sample_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from dashboard.models import ServerUser, SystemLog
from datetime import timedelta
from django.utils import timezone


class Command(BaseCommand):
    help = 'Create sample data for testing the dashboard'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample data...'))

        # Create sample users
        self.stdout.write(self.style.HTTP_INFO('\n--- Creating Users ---'))
        sample_users = [
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'department': 'IT Support'
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'department': 'Network'
            },
            {
                'username': 'bob_johnson',
                'email': 'bob@example.com',
                'first_name': 'Bob',
                'last_name': 'Johnson',
                'department': 'Security'
            },
            {
                'username': 'alice_brown',
                'email': 'alice@example.com',
                'first_name': 'Alice',
                'last_name': 'Brown',
                'department': 'Database'
            },
            {
                'username': 'charlie_white',
                'email': 'charlie@example.com',
                'first_name': 'Charlie',
                'last_name': 'White',
                'department': 'Infrastructure'
            },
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
                    department=user_data.get('department', '')
                )
                self.stdout.write(
                    self.style.SUCCESS(f'✓ User created: {user_data["username"]}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'✗ User already exists: {user_data["username"]}')
                )

        # Create sample logs
        self.stdout.write(self.style.HTTP_INFO('\n--- Creating System Logs ---'))
        sample_logs = [
            {
                'level': 'INFO',
                'component': 'Authentication',
                'message': 'User login successful - john_doe logged in from 192.168.1.100'
            },
            {
                'level': 'WARNING',
                'component': 'Database',
                'message': 'Database connection timeout - Connection to primary database took 5000ms'
            },
            {
                'level': 'ERROR',
                'component': 'API',
                'message': 'API request failed - Timeout connecting to external API service'
            },
            {
                'level': 'DEBUG',
                'component': 'System',
                'message': 'Debug information - Cache cleared successfully'
            },
            {
                'level': 'CRITICAL',
                'component': 'Security',
                'message': 'Critical security issue detected - Multiple failed login attempts detected'
            },
            {
                'level': 'INFO',
                'component': 'Backup',
                'message': 'Backup completed successfully - 250GB backed up in 45 minutes'
            },
            {
                'level': 'WARNING',
                'component': 'Storage',
                'message': 'Storage warning - Disk usage at 85% capacity'
            },
            {
                'level': 'ERROR',
                'component': 'Network',
                'message': 'Network interface down - eth0 interface is down'
            },
        ]

        for log_data in sample_logs:
            log = SystemLog.objects.create(
                level=log_data['level'],
                component=log_data['component'],
                message=log_data['message']
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Log created: {log_data["component"]} - {log_data["level"]}'
                )
            )

        self.stdout.write(
            self.style.SUCCESS('\n✓ Sample data created successfully!')
        )
        self.stdout.write(
            self.style.SUCCESS(
                '\nYou can now login with username "john_doe" and password "TestPassword123!"'
            )
        )
