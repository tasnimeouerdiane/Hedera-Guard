# agent_app/api.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from django.core.files.storage import default_storage
from django.conf import settings
from pathlib import Path
from backend_agent.blockchain.hederaguard import audit_and_publish

class AuditAPI(APIView):
    parser_classes = [MultiPartParser]
    def post(self, request):
        f = request.FILES["contract"]
        p = default_storage.save(f"contracts/{f.name}", f)
        full = Path(settings.MEDIA_ROOT)/p
        payload = audit_and_publish(str(full))
        return Response(payload, status=201)
