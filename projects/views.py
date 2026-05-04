# projects/views.py
from datetime import datetime
from django.utils.text import slugify

from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, NotFound

from common.utils import get_db_handle
from generic_serializers.serializers import ResponseSerializer
from .serializers import ProjectSerializer

from rest_framework.parsers import JSONParser, FormParser, MultiPartParser


class ProjectViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def _projects(self):
        return get_db_handle().projects

    def list(self, request):
        col = self._projects()
        projects = list(col.find().sort("created_at", -1))
        for p in projects:
            p["_id"] = str(p.get("_id"))
        responses = ResponseSerializer({
            "code": 200, "status": "success", "recordsTotal": len(projects),
            "data": projects, "error": None
        }).data
        return Response(responses)

    def retrieve(self, request, pk=None):
        col = self._projects()
        doc = col.find_one({"id": pk})
        if not doc:
            raise NotFound(f"Project with id '{pk}' not found")
        doc["_id"] = str(doc.get("_id"))
        responses = ResponseSerializer({
            "code": 200, "status": "success", "recordsTotal": 1,
            "data": doc, "error": None
        }).data
        return Response(responses)

    def create(self, request):
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        col = self._projects()

        print(serializer.validated_data)

        data = serializer.validated_data
        # cek duplikat id
        if col.find_one({"id": data["id"]}):
            raise ValidationError(f"Project with id '{data['id']}' already exists.")

        # generate slug unik dari name
        base = slugify(data["name"]) or "project"
        slug = base
        i = 1
        while col.find_one({"slug": slug}):
            i += 1
            slug = f"{base}-{i}"

        now = datetime.utcnow()
        user = getattr(request.user, "username", "system")

        doc = {
            **data,
            "slug": slug,
            "created_at": now,
            "updated_at": now,
            "created_by": user,
            "updated_by": user,
        }

        try:
            res = col.insert_one(doc)
            ok = bool(res.inserted_id)
            err = None
        except Exception as e:
            ok = False
            err = str(e)

        if not ok:
            return Response({
                "code": 500, "status": "error", "recordsTotal": 0,
                "data": None, "error": f"Failed to create project: {err}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            "code": 201, "status": "success", "recordsTotal": 1,
            "data": {"message": "Project created successfully"}, "error": None
        }, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        """Handle PUT & PATCH. PATCH = partial."""
        partial = request.method.lower() == "patch"
        col = self._projects()

        current = col.find_one({"id": pk})
        if not current:
            raise NotFound("Project not found")

        serializer = ProjectSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # cegah ubah id
        if "id" in data and data["id"] != pk:
            raise ValidationError("Changing 'id' is not allowed.")

        # Hanya set field yang berubah + metadata
        patch = {
            **data,
            "updated_at": datetime.utcnow(),
            "updated_by": getattr(request.user, "username", "system"),
        }
        patch.pop("_id", None)  # safety: jangan menyentuh _id Mongo

        res = col.update_one({"id": pk}, {"$set": patch})

        return Response({
            "code": 200,
            "status": "success",
            "recordsTotal": 1,
            "data": {
                "message": "Project updated successfully",
                "matched": res.matched_count,
                "modified": res.modified_count
            },
            "error": None
        })

    def destroy(self, request, pk=None):
        col = self._projects()
        res = col.delete_one({"id": pk})
        if res.deleted_count == 0:
            raise NotFound(f"Project with id '{pk}' not found")
        return Response({
            "code": 200, "status": "success", "recordsTotal": 1,
            "data": {"message": "Project deleted successfully"}, "error": None
        }, status=status.HTTP_200_OK)
