"""
ASGI config for unique_image_identification_and_ownership_monitoring_using_blockchain project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'unique_image_identification_and_ownership_monitoring_using_blockchain.settings')

application = get_asgi_application()
