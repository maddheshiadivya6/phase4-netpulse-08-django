from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Device


class SeedDevicesTests(TestCase):
    def test_seed_creates_expected_devices_and_is_idempotent(self):
        first_output = StringIO()
        call_command('seed_devices', stdout=first_output)

        self.assertEqual(Device.objects.count(), 15)
        self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
        self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
        self.assertEqual(Device.objects.values('location').distinct().count(), 5)
        self.assertIn('Created: 15', first_output.getvalue())

        second_output = StringIO()
        call_command('seed_devices', stdout=second_output)
        self.assertEqual(Device.objects.count(), 15)
        self.assertIn('Created: 0', second_output.getvalue())
        self.assertIn('Already existed: 15', second_output.getvalue())

    def test_seed_preserves_existing_matching_and_learner_records(self):
        matching = Device.objects.create(
            device_id='NP-RTR-001', device_name='Learner edited router',
            device_type=Device.DeviceType.ROUTER, ip_address='192.168.10.1',
            status=Device.Status.OFFLINE, location='Pune',
        )
        learner_device = Device.objects.create(
            device_id='STUDENT-001', device_name='Learner device',
            device_type=Device.DeviceType.SERVER, ip_address='192.168.20.1',
            location='Delhi',
        )

        output = StringIO()
        call_command('seed_devices', stdout=output)

        matching.refresh_from_db()
        learner_device.refresh_from_db()
        self.assertEqual(Device.objects.count(), 16)
        self.assertEqual(matching.device_name, 'Learner edited router')
        self.assertEqual(matching.location, 'Pune')
        self.assertEqual(learner_device.device_name, 'Learner device')
        self.assertIn('Created: 14', output.getvalue())
        self.assertIn('Already existed: 1', output.getvalue())