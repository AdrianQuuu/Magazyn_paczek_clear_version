from rest_framework import serializers
from .models import Package, Location


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'name', 'description']


class PackageSerializer(serializers.ModelSerializer):
    courier = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    utilized_dock = serializers.CharField(read_only=True)
    days_in_storage = serializers.IntegerField(read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    
    class Meta:
        model = Package
        fields = [
            'id', 'tracking_number', 'courier', 'status', 'created_at',
            'rampa', 'unloading_date', 'location', 'location_name', 'location_date',
            'delivery_address', 'utilized_at', 'utilized_dock', 'days_in_storage'
        ]
    
    def validate_tracking_number(self, value):
        """Validate tracking number minimum length"""
        if len(value) < 5:
            raise serializers.ValidationError("Tracking number must be at least 5 characters long")
        return value
