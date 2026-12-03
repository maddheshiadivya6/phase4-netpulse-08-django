from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .admin import DeviceAdmin
from .models import Device


def make_device(device_id, name, device_type, ip, location, status=Device.Status.ONLINE):
	return Device.objects.create(
		device_id=device_id,
		device_name=name,
		device_type=device_type,
		ip_address=ip,
		status=status,
		location=location,
	)


class DeviceModelAdminTests(TestCase):
	def test_default_status_and_string_representation(self):
		device = Device.objects.create(
			device_id='NP-TEST-001',
			device_name='Test Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.1.1',
			location='Chennai',
		)

		self.assertEqual(device.status, Device.Status.ONLINE)
		self.assertEqual(str(device), 'NP-TEST-001 - Test Router')

	def test_device_id_must_be_unique(self):
		make_device('NP-TEST-001', 'Router One', Device.DeviceType.ROUTER, '192.168.1.1', 'Chennai')

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				make_device('NP-TEST-001', 'Router Two', Device.DeviceType.ROUTER, '192.168.1.2', 'Mumbai')

	def test_admin_registration_and_configuration(self):
		self.assertIn(Device, admin.site._registry)
		device_admin = admin.site._registry[Device]
		self.assertIsInstance(device_admin, DeviceAdmin)
		self.assertEqual(device_admin.list_display, ('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location'))
		self.assertEqual(device_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(device_admin.ordering, ('device_id',))


class DashboardTests(TestCase):
	def test_dashboard_totals_are_calculated_from_database(self):
		make_device('NP-R-001', 'Chennai Router', Device.DeviceType.ROUTER, '10.0.0.1', 'Chennai')
		make_device('NP-S-001', 'Mumbai Switch', Device.DeviceType.SWITCH, '10.0.1.1', 'Mumbai', Device.Status.OFFLINE)
		make_device('NP-V-001', 'Chennai Server', Device.DeviceType.SERVER, '10.0.2.1', 'Chennai')

		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 2)
		self.assertEqual(response.context['offline_devices'], 1)
		self.assertEqual(response.context['location_count'], 2)
		self.assertContains(response, 'Recent devices')

	def test_empty_dashboard_displays_zero_totals(self):
		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.context['total_devices'], 0)
		self.assertEqual(response.context['online_devices'], 0)
		self.assertEqual(response.context['offline_devices'], 0)
		self.assertEqual(response.context['location_count'], 0)
		self.assertContains(response, 'No devices yet')


class DeviceInventoryTests(TestCase):
	def setUp(self):
		make_device('NP-R-001', 'Chennai Core Router', Device.DeviceType.ROUTER, '10.10.0.1', 'Chennai')
		make_device('NP-S-001', 'Bengaluru Access Switch', Device.DeviceType.SWITCH, '10.10.0.2', 'Bengaluru', Device.Status.OFFLINE)
		make_device('NP-V-001', 'Hyderabad App Server', Device.DeviceType.SERVER, '10.10.0.3', 'Hyderabad')
		make_device('NP-R-002', 'Coimbatore Edge Router', Device.DeviceType.ROUTER, '10.10.0.4', 'Coimbatore')

	def test_inventory_lists_device_fields_and_admin_add_link(self):
		response = self.client.get(reverse('device_list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'NP-R-001')
		self.assertContains(response, 'Chennai Core Router')
		self.assertContains(response, '10.10.0.1')
		self.assertContains(response, reverse('admin:devices_device_add'))
		self.assertContains(response, 'Created')

	def test_search_matches_name_id_ip_and_location(self):
		for query, expected_id in (
			('Core Router', 'NP-R-001'),
			('NP-S-001', 'NP-S-001'),
			('10.10.0.3', 'NP-V-001'),
			('Coimbatore', 'NP-R-002'),
		):
			with self.subTest(query=query):
				response = self.client.get(reverse('device_list'), {'q': query})
				self.assertContains(response, expected_id)
				self.assertEqual(len(response.context['devices']), 1)

	def test_type_status_and_combined_filters(self):
		response = self.client.get(reverse('device_list'), {'device_type': 'Switch'})
		self.assertEqual([device.device_id for device in response.context['devices']], ['NP-S-001'])

		response = self.client.get(reverse('device_list'), {'status': 'Offline'})
		self.assertEqual([device.device_id for device in response.context['devices']], ['NP-S-001'])

		response = self.client.get(reverse('device_list'), {'device_type': 'Router', 'status': 'Online'})
		self.assertEqual([device.device_id for device in response.context['devices']], ['NP-R-001', 'NP-R-002'])

	def test_empty_state_and_invalid_filter_values(self):
		response = self.client.get(reverse('device_list'), {'q': 'not-a-device'})
		self.assertEqual(response.context['devices'].count(), 0)
		self.assertContains(response, 'No matching devices')

		response = self.client.get(reverse('device_list'), {'device_type': '<script>', 'status': 'invalid'})
		self.assertEqual(response.context['devices'].count(), 4)
		self.assertEqual(response.context['selected_type'], '')
		self.assertEqual(response.context['selected_status'], '')
