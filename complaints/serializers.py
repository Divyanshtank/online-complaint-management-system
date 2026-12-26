from rest_framework import serializers
from .models import Complaint, ComplaintUpdate

class ComplaintUpdateSerializer(serializers.ModelSerializer):
    updated_by = serializers.StringRelatedField()

    class Meta:
        model = ComplaintUpdate
        fields = ['status', 'remark', 'updated_by', 'timestamp']

class ComplaintSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    updates = ComplaintUpdateSerializer(many=True, read_only=True)

    class Meta:
        model = Complaint
        fields = ['tracking_id', 'title', 'category', 'status', 'created_at', 'updated_at', 'updates']