from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse

from .models import Device


def dashboard(request):
	devices = Device.objects.all()
	context = {
		'total_devices': devices.count(),
		'online_devices': devices.filter(status=Device.Status.ONLINE).count(),
		'offline_devices': devices.filter(status=Device.Status.OFFLINE).count(),
		'location_count': devices.values('location').distinct().count(),
		'recent_devices': devices[:5],
	}
	return render(request, 'devices/dashboard.html', context)


def device_list(request):
	search_query = request.GET.get('q', '').strip()[:100]
	device_type = request.GET.get('device_type', '')
	status = request.GET.get('status', '')

	valid_types = {value for value, _label in Device.DeviceType.choices}
	valid_statuses = {value for value, _label in Device.Status.choices}
	if device_type not in valid_types:
		device_type = ''
	if status not in valid_statuses:
		status = ''

	devices = Device.objects.all()
	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)
	if device_type:
		devices = devices.filter(device_type=device_type)
	if status:
		devices = devices.filter(status=status)

	return render(request, 'devices/device_list.html', {
		'devices': devices,
		'search_query': search_query,
		'selected_type': device_type,
		'selected_status': status,
		'device_types': Device.DeviceType.choices,
		'statuses': Device.Status.choices,
		'add_device_url': reverse('admin:devices_device_add'),
	})
