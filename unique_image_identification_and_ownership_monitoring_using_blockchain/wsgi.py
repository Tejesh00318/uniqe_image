"""
WSGI config for unique_image_identification_and_ownership_monitoring_using_blockchain project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'unique_image_identification_and_ownership_monitoring_using_blockchain.settings')

application = get_wsgi_application()
