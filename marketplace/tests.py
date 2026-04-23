from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BookingRequest, Review, Skill


class MarketplaceFlowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='Password123!')
        self.requester = User.objects.create_user(username='requester', password='Password123!')
        self.other_user = User.objects.create_user(username='other', password='Password123!')
        self.skill = Skill.objects.create(
            owner=self.owner,
            title='Calculus Tutoring',
            description='Weekly tutoring sessions',
            category='Tutoring',
            is_free=False,
            price='25.00',
            contact_preference='Platform Message',
            availability_status='Open',
        )

    def test_review_requires_booking_request(self):
        self.client.login(username='requester', password='Password123!')

        response = self.client.post(
            reverse('marketplace:add_review', args=[self.skill.id]),
            {'rating': 5, 'comment': 'Excellent help'},
            follow=True,
        )

        self.assertRedirects(response, reverse('marketplace:skill_detail', args=[self.skill.id]))
        self.assertFalse(Review.objects.filter(skill=self.skill, reviewer=self.requester).exists())
        messages = list(response.context['messages'])
        self.assertTrue(
            any('Submit a booking request before leaving a review.' in str(message) for message in messages)
        )

    def test_review_allowed_after_booking_request(self):
        BookingRequest.objects.create(
            skill=self.skill,
            requester=self.requester,
            message='Can we meet next week?',
            preferred_date='2026-05-01',
        )
        self.client.login(username='requester', password='Password123!')

        response = self.client.post(
            reverse('marketplace:add_review', args=[self.skill.id]),
            {'rating': 5, 'comment': 'Excellent help'},
            follow=True,
        )

        self.assertRedirects(response, reverse('marketplace:skill_detail', args=[self.skill.id]))
        self.assertTrue(Review.objects.filter(skill=self.skill, reviewer=self.requester).exists())

    def test_skill_owner_can_approve_booking_request(self):
        booking_request = BookingRequest.objects.create(
            skill=self.skill,
            requester=self.requester,
            message='Can we meet next week?',
            preferred_date='2026-05-01',
        )
        self.client.login(username='owner', password='Password123!')

        response = self.client.post(
            reverse(
                'marketplace:update_booking_request_status',
                args=[booking_request.id, 'Approved'],
            ),
            follow=True,
        )

        self.assertRedirects(response, reverse('marketplace:dashboard'))
        booking_request.refresh_from_db()
        self.assertEqual(booking_request.status, 'Approved')

    def test_non_owner_cannot_update_booking_request_status(self):
        booking_request = BookingRequest.objects.create(
            skill=self.skill,
            requester=self.requester,
            message='Can we meet next week?',
            preferred_date='2026-05-01',
        )
        self.client.login(username='other', password='Password123!')

        response = self.client.post(
            reverse(
                'marketplace:update_booking_request_status',
                args=[booking_request.id, 'Declined'],
            )
        )

        self.assertEqual(response.status_code, 404)
        booking_request.refresh_from_db()
        self.assertEqual(booking_request.status, 'Pending')

    def test_duplicate_active_booking_request_is_blocked(self):
        BookingRequest.objects.create(
            skill=self.skill,
            requester=self.requester,
            message='First request',
            preferred_date='2026-05-01',
            status='Pending',
        )
        self.client.login(username='requester', password='Password123!')

        response = self.client.post(
            reverse('marketplace:add_booking_request', args=[self.skill.id]),
            {'preferred_date': '2026-05-08', 'message': 'Second request'},
            follow=True,
        )

        self.assertRedirects(response, reverse('marketplace:skill_detail', args=[self.skill.id]))
        self.assertEqual(
            BookingRequest.objects.filter(skill=self.skill, requester=self.requester).count(),
            1,
        )

    def test_closed_skill_rejects_new_booking_request(self):
        self.skill.availability_status = 'Closed'
        self.skill.save(update_fields=['availability_status'])
        self.client.login(username='requester', password='Password123!')

        response = self.client.post(
            reverse('marketplace:add_booking_request', args=[self.skill.id]),
            {'preferred_date': '2026-05-08', 'message': 'Please book me'},
            follow=True,
        )

        self.assertRedirects(response, reverse('marketplace:skill_detail', args=[self.skill.id]))
        self.assertFalse(
            BookingRequest.objects.filter(skill=self.skill, requester=self.requester).exists()
        )

    def test_skill_list_filters_by_category_and_pricing(self):
        Skill.objects.create(
            owner=self.owner,
            title='Resume Review',
            description='Resume edits',
            category='Writing',
            is_free=True,
            contact_preference='Platform Message',
            availability_status='Open',
        )

        response = self.client.get(
            reverse('marketplace:skill_list'),
            {'category': 'Writing', 'pricing': 'free'},
        )

        self.assertEqual(response.status_code, 200)
        skills = list(response.context['skills'])
        self.assertEqual(len(skills), 1)
        self.assertEqual(skills[0].title, 'Resume Review')
