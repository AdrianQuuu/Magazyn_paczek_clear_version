from django.db import models
from django.utils import timezone


def couriers(tracking_number):
    """Detect courier based on tracking number prefix"""
    if not tracking_number:
        return "Nieznany"
    
    tracking_number = tracking_number.upper()
    
    if tracking_number.startswith('1Z'):
        return "UPS"
    elif tracking_number.startswith('60'):
        return "Inpost"
    elif tracking_number.startswith('%'):
        return "DPD"
    elif tracking_number.startswith('A0'):
        return "ONE"
    else:
        return "Nieznany"


class Location(models.Model):
    """Warehouse storage location"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Lokalizacja"
        verbose_name_plural = "Lokalizacje"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Package(models.Model):
    """Package model for warehouse management"""
    STATUS_CHOICES = [
        ('składowana', 'Składowana'),
        ('wyjaśniona', 'Wyjaśniona'),
        ('odesłana', 'Odesłana'),
    ]
    
    # Basic info
    tracking_number = models.CharField(max_length=100, unique=True)
    courier = models.CharField(max_length=50, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='składowana')
    
    # Unloading
    rampa = models.CharField(max_length=50, blank=True)
    unloading_date = models.DateTimeField(null=True, blank=True)
    
    # Location
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True)
    location_date = models.DateTimeField(null=True, blank=True)
    
    # Delivery
    delivery_address = models.TextField(blank=True)
    
    # Utilization
    utilized_at = models.DateTimeField(null=True, blank=True)
    utilized_dock = models.CharField(max_length=20, blank=True, editable=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Paczka"
        verbose_name_plural = "Paczki"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.tracking_number} ({self.courier})"
    
    def save(self, *args, **kwargs):
        """Auto-detect courier from tracking number"""
        self.courier = couriers(self.tracking_number)
        super().save(*args, **kwargs)
    
    def generate_utilized_dock(self):
        """Generate utilization document number (UT00001 format)"""
        if not self.utilized_at:
            self.utilized_at = timezone.now()
        
        # Get the count of already utilized packages
        count = Package.objects.filter(utilized_at__isnull=False).count() + 1
        self.utilized_dock = f'UT{count:05d}'
        self.save()
    
    def is_utilized(self):
        """Check if package is utilized"""
        return self.utilized_at is not None
    
    @property
    def days_in_storage(self):
        """Calculate days in storage"""
        end_date = timezone.now()
        delta = end_date - self.created_at
        return delta.days
