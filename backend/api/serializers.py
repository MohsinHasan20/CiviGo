from rest_framework import serializers
from .models import User, Department, Complaint, Attachment, ComplaintUpdate, Feedback
from django.contrib.auth.hashers import make_password

class UserSerializer(serializers.ModelSerializer):
    departmentName = serializers.SerializerMethodField()
    departmentId = serializers.IntegerField(source='department.id', read_only=True)
    createdAt = serializers.DateTimeField(source='date_joined', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'role', 'full_name', 'email', 'phone', 'ward', 'address', 'pincode', 'designation', 'departmentId', 'departmentName', 'active', 'createdAt']

    def get_departmentName(self, obj):
        return obj.department.name if obj.department else None

class DepartmentSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'head', 'email', 'phone', 'active', 'createdAt']

class AttachmentSerializer(serializers.ModelSerializer):
    fileName = serializers.CharField(source='file_name', read_only=True)
    contentType = serializers.CharField(source='content_type', read_only=True)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = Attachment
        fields = ['id', 'fileName', 'contentType', 'size', 'url', 'resolution', 'createdAt']

class ComplaintUpdateSerializer(serializers.ModelSerializer):
    fromStatus = serializers.CharField(source='from_status', read_only=True)
    toStatus = serializers.CharField(source='to_status', read_only=True)
    byName = serializers.CharField(source='by_name', read_only=True)
    byRole = serializers.CharField(source='by_role', read_only=True)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = ComplaintUpdate
        fields = ['id', 'fromStatus', 'toStatus', 'remark', 'byName', 'byRole', 'createdAt']

class FeedbackSerializer(serializers.ModelSerializer):
    citizenName = serializers.CharField(source='citizen_name', read_only=True)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)
    updatedAt = serializers.DateTimeField(source='updated_at', read_only=True)

    class Meta:
        model = Feedback
        fields = ['id', 'rating', 'comment', 'citizenName', 'createdAt', 'updatedAt']

class ComplaintSerializer(serializers.ModelSerializer):
    categoryLabel = serializers.CharField(source='category', read_only=True)
    departmentId = serializers.IntegerField(source='department.id', read_only=True)
    departmentName = serializers.SerializerMethodField()
    wardName = serializers.CharField(source='ward', read_only=True)
    citizenId = serializers.IntegerField(source='citizen.id', read_only=True)
    citizenName = serializers.SerializerMethodField()
    assignedOfficerId = serializers.IntegerField(source='assigned_officer.id', read_only=True)
    assignedOfficerName = serializers.SerializerMethodField()
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)
    updatedAt = serializers.DateTimeField(source='updated_at', read_only=True)
    resolvedAt = serializers.DateTimeField(source='resolved_at', read_only=True)
    
    attachments = AttachmentSerializer(many=True, read_only=True)
    timeline = ComplaintUpdateSerializer(many=True, read_only=True)
    feedback = FeedbackSerializer(read_only=True)

    class Meta:
        model = Complaint
        fields = ['id', 'title', 'description', 'category', 'categoryLabel', 'status', 'priority', 'departmentId', 'departmentName', 'wardName', 'landmark', 'pincode', 'latitude', 'longitude', 'citizenId', 'citizenName', 'assignedOfficerId', 'assignedOfficerName', 'createdAt', 'updatedAt', 'resolvedAt', 'attachments', 'timeline', 'feedback']

    def get_departmentName(self, obj):
        return obj.department.name if obj.department else None

    def get_citizenName(self, obj):
        return obj.citizen.full_name if obj.citizen else None

    def get_assignedOfficerName(self, obj):
        return obj.assigned_officer.full_name if obj.assigned_officer else None
