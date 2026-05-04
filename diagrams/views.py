from datetime import datetime
from rest_framework import viewsets, status

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, NotFound

from common.utils import get_db_handle
from generic_serializers.serializers import ResponseSerializer
from .serializers import DiagramSerializer, C4_LEVELS

from rest_framework.parsers import JSONParser, FormParser, MultiPartParser

class DiagramViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def _db(self):
        db = get_db_handle()
        return db, db.diagrams, db.projects

    def list(self, request):
        db, diagrams, _projects = self._db()
        f = {}
        # filter opsional
        pid = request.query_params.get("project")
        lvl = request.query_params.get("c4_level")
        if pid:
            f["project_id"] = pid
        if lvl:
            f["c4_level"] = lvl

        items = list(diagrams.find(f).sort("created_at", -1))
        for d in items:
            d["_id"] = str(d.get("_id"))

        responses = ResponseSerializer({
            "code": 200, "status": "success", "recordsTotal": len(items),
            "data": items, "error": None
        }).data
        return Response(responses)

    def retrieve(self, request, pk=None):
        _, diagrams, _ = self._db()
        doc = diagrams.find_one({"id": pk})
        if not doc:
            raise NotFound(f"Diagram with id '{pk}' not found")
        doc["_id"] = str(doc.get("_id"))
        responses = ResponseSerializer({
            "code": 200, "status": "success", "recordsTotal": 1,
            "data": doc, "error": None
        }).data
        return Response(responses)

    def create(self, request):
        serializer = DiagramSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        _, diagrams, projects = self._db()
        data = serializer.validated_data

        # cek duplikat id
        if diagrams.find_one({"id": data["id"]}):
            raise ValidationError(f"Diagram with id '{data['id']}' already exists.")

        # pastikan project parent ada
        if not projects.find_one({"id": data["project_id"]}):
            raise ValidationError(f"Project '{data['project_id']}' not found.")

        now = datetime.utcnow()
        user = request.user.username
        doc = {
            **data,
            "created_at": now,
            "updated_at": now,
            "created_by": user,
            "updated_by": user,
        }

        try:
            res = diagrams.insert_one(doc)
            ok = bool(res.inserted_id)
        except Exception as e:
            ok = False
            err = str(e)

        if not ok:
            return Response({
                "code": 500, "status": "error", "recordsTotal": 0,
                "data": None, "error": f"Failed to create diagram: {err}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            "code": 201, "status": "success", "recordsTotal": 1,
            "data": {"message": "Diagram created successfully"}, "error": None
        }, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        partial = request.method.lower() == "patch"
        _, diagrams, projects = self._db()

        current = diagrams.find_one({"id": pk})
        if not current:
            raise NotFound("Diagram not found")

        serializer = DiagramSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if "id" in data and data["id"] != pk:
            raise ValidationError("Changing 'id' is not allowed.")

        if "project_id" in data and not projects.find_one({"id": data["project_id"]}):
            raise ValidationError(f"Project '{data['project_id']}' not found.")

        # Opsi 1 (set minimal): hanya field yang berubah + metadata
        patch = {**data, "updated_at": datetime.utcnow(), "updated_by": request.user.username}
        patch.pop("_id", None)  # safety

        # Eksekusi update dengan operator $set
        res = diagrams.update_one({"id": pk}, {"$set": patch})

        return Response({
            "code": 200,
            "status": "success",
            "recordsTotal": 1,
            "data": {"message": "Diagram updated successfully", "matched": res.matched_count, "modified": res.modified_count},
            "error": None
        })

    def destroy(self, request, pk=None):
        _, diagrams, _ = self._db()
        res = diagrams.delete_one({"id": pk})
        if res.deleted_count == 0:
            raise NotFound(f"Diagram with id '{pk}' not found")
        return Response({
            "code": 200, "status": "success", "recordsTotal": 1,
            "data": {"message": "Diagram deleted successfully"}, "error": None
        }, status=status.HTTP_200_OK)
