from django.core.management.base import BaseCommand

from devices.models import Device


SEED_DEVICES = [
    ('NP-RTR-001', 'Chennai Core Router', 'Router', '10.10.1.1', 'Online', 'Chennai'),
    ('NP-RTR-002', 'Bengaluru Edge Router', 'Router', '10.10.2.1', 'Online', 'Bengaluru'),
    ('NP-RTR-003', 'Hyderabad Branch Router', 'Router', '10.10.3.1', 'Offline', 'Hyderabad'),
    ('NP-RTR-004', 'Coimbatore WAN Router', 'Router', '10.10.4.1', 'Online', 'Coimbatore'),
    ('NP-RTR-005', 'Mumbai Core Router', 'Router', '10.10.5.1', 'Online', 'Mumbai'),
    ('NP-SW-001', 'Chennai Distribution Switch', 'Switch', '10.10.1.11', 'Online', 'Chennai'),
    ('NP-SW-002', 'Bengaluru Access Switch', 'Switch', '10.10.2.11', 'Offline', 'Bengaluru'),
    ('NP-SW-003', 'Hyderabad Core Switch', 'Switch', '10.10.3.11', 'Online', 'Hyderabad'),
    ('NP-SW-004', 'Coimbatore Access Switch', 'Switch', '10.10.4.11', 'Online', 'Coimbatore'),
    ('NP-SW-005', 'Mumbai Distribution Switch', 'Switch', '10.10.5.11', 'Offline', 'Mumbai'),
    ('NP-SRV-001', 'Chennai Application Server', 'Server', '10.10.1.21', 'Online', 'Chennai'),
    ('NP-SRV-002', 'Bengaluru Database Server', 'Server', '10.10.2.21', 'Online', 'Bengaluru'),
    ('NP-SRV-003', 'Hyderabad Backup Server', 'Server', '10.10.3.21', 'Offline', 'Hyderabad'),
    ('NP-SRV-004', 'Coimbatore Monitoring Server', 'Server', '10.10.4.21', 'Online', 'Coimbatore'),
    ('NP-SRV-005', 'Mumbai File Server', 'Server', '10.10.5.21', 'Online', 'Mumbai'),
]


class Command(BaseCommand):
    help = 'Create the 15 NetPulse example devices without overwriting existing records.'

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0

        for device_id, name, device_type, ip, status, location in SEED_DEVICES:
            _device, created = Device.objects.get_or_create(
                device_id=device_id,
                defaults={
                    'device_name': name,
                    'device_type': device_type,
                    'ip_address': ip,
                    'status': status,
                    'location': location,
                },
            )
            if created:
                created_count += 1
            else:
                existing_count += 1

        self.stdout.write(self.style.SUCCESS(f'Created: {created_count}'))
        self.stdout.write(f'Already existed: {existing_count}')
        self.stdout.write(f'Current total devices: {Device.objects.count()}')