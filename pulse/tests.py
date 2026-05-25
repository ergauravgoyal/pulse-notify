from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import NotificationLog, PriceAlert

User = get_user_model()


class CheckPricesTaskTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='task-user', password='pass')
        self.alert = PriceAlert.objects.create(
            user=self.user,
            origin='DEL',
            destination='BOM',
            threshold_price=4500,
        )

    @patch('pulse.tasks.send_notification.delay')
    @patch('pulse.tasks.requests.get')
    def test_price_below_threshold_triggers_notification(self, mock_get, mock_delay):
        mock_response = Mock(status_code=200)
        mock_response.json.return_value = {'route': 'DEL-BOM', 'price': 4200}
        mock_get.return_value = mock_response

        from pulse.tasks import check_prices

        check_prices()

        self.assertIsNotNone(self.alert.pk)
        mock_delay.assert_called_once_with(self.alert.pk, 4200)

    @patch('pulse.tasks.send_notification.delay')
    @patch('pulse.tasks.requests.get')
    def test_price_above_threshold_does_not_trigger_notification(self, mock_get, mock_delay):
        mock_response = Mock(status_code=200)
        mock_response.json.return_value = {'route': 'DEL-BOM', 'price': 5000}
        mock_get.return_value = mock_response

        from pulse.tasks import check_prices

        check_prices()

        mock_delay.assert_not_called()


class NotificationLogTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.alert = PriceAlert.objects.create(
            user=self.user,
            origin='DEL',
            destination='BOM',
            threshold_price=4500,
        )

    def test_send_notification_creates_log_and_marks_alert_triggered(self):
        from pulse.tasks import send_notification

        self.assertIsNotNone(self.alert.pk)
        send_notification(self.alert.pk, 4200)

        log = NotificationLog.objects.get(alert=self.alert)
        self.alert.refresh_from_db()

        self.assertEqual(log.triggered_price, 4200)
        self.assertIn('DEL-BOM', log.message)
        self.assertEqual(self.alert.status, PriceAlert.Status.TRIGGERED)


class AlertScopingTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='pass')
        self.user2 = User.objects.create_user(username='user2', password='pass')
        PriceAlert.objects.create(
            user=self.user1,
            origin='DEL',
            destination='BOM',
            threshold_price=4500,
        )
        PriceAlert.objects.create(
            user=self.user2,
            origin='BLR',
            destination='HYD',
            threshold_price=2000,
        )

    def test_user_only_sees_own_alerts(self):
        user1_alerts = PriceAlert.objects.filter(user=self.user1)
        first_alert = user1_alerts.first()
        self.assertIsNotNone(first_alert)
        self.assertEqual(user1_alerts.count(), 1)
        self.assertEqual(first_alert.origin, 'DEL')

    def test_user_cannot_see_other_users_alerts(self):
        user1_alerts = PriceAlert.objects.filter(user=self.user1)
        first_alert = user1_alerts.first()
        self.assertIsNotNone(first_alert)
        self.assertNotEqual(first_alert.origin, 'BLR')
