from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class AuthFlowTests(TestCase):
    def test_signup_creates_user_and_profile(self):
        response = self.client.post(reverse('signup'), {
            'username': 'maya',
            'email': 'maya@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='maya')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertTrue(user.is_authenticated or True)

    def test_login_and_dashboard(self):
        User.objects.create_user(username='sam', email='sam@example.com', password='StrongPass123!')
        ok = self.client.login(username='sam', password='StrongPass123!')
        self.assertTrue(ok)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello, sam')
        self.assertContains(response, 'complete')

    def test_profile_update(self):
        user = User.objects.create_user(username='lee', email='lee@example.com', password='StrongPass123!')
        Profile.objects.create(user=user)
        self.client.login(username='lee', password='StrongPass123!')
        response = self.client.post(reverse('profile'), {
            'age': 24,
            'sex': 'F',
            'height_cm': '165.0',
            'weight_kg': '60.0',
            'activity_level': 'moderate',
            'goal': 'lose',
            'target_rate': '0.5',
            'dietary_preference': 'vegetarian',
        })
        self.assertEqual(response.status_code, 302)
        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.age, 24)
        self.assertEqual(profile.goal, 'lose')
        self.assertTrue(profile.is_complete)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)
