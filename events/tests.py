from datetime import date

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Event


class EventHubApiTests(APITestCase):
    def setUp(self):
        self.event = Event.objects.create(
            title='PyCon India 2025',
            venue='NIMHANS Convention Centre, Bangalore',
            date=date(2025, 9, 20),
            total_seats=500,
            available_seats=500,
            status='upcoming',
        )

    def test_create_reservation_deducts_seats(self):
        response = self.client.post(
            reverse('reservation-list'),
            {
                'event': self.event.id,
                'attendee_name': 'Priya Sharma',
                'attendee_email': 'priya@example.com',
                'seats_reserved': 2,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 498)

    def test_overbooking_returns_error(self):
        self.event.available_seats = 1
        self.event.save(update_fields=['available_seats'])

        response = self.client.post(
            reverse('reservation-list'),
            {
                'event': self.event.id,
                'attendee_name': 'Priya Sharma',
                'attendee_email': 'priya@example.com',
                'seats_reserved': 2,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Only 1 seat(s) available.', str(response.data))

    def test_cancel_reservation_restores_seats(self):
        reservation_response = self.client.post(
            reverse('reservation-list'),
            {
                'event': self.event.id,
                'attendee_name': 'Priya Sharma',
                'attendee_email': 'priya@example.com',
                'seats_reserved': 3,
            },
            format='json',
        )
        reservation_id = reservation_response.data['id']

        response = self.client.post(
            reverse('reservation-cancel', args=[reservation_id]),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'cancelled')
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 500)

    def test_event_filters(self):
        response = self.client.get(
            reverse('event-list'),
            {'status': 'upcoming', 'venue': 'NIMHANS'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
