from django.contrib import admin
from .models import Package, Location


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'courier', 'status', 'rampa', 'location', 'created_at', 'days_in_storage')
    list_filter = ('status', 'courier', 'created_at', 'unloading_date')
    search_fields = ('tracking_number', 'courier', 'delivery_address')
    readonly_fields = ('courier', 'created_at', 'utilized_dock', 'days_in_storage', 'updated_at')
    
    fieldsets = (
        ('Informacje podstawowe', {
            'fields': ('tracking_number', 'courier', 'status', 'created_at', 'updated_at')
        }),
        ('Rozładunek', {
            'fields': ('rampa', 'unloading_date')
        }),
        ('Lokalizacja', {
            'fields': ('location', 'location_date')
        }),
        ('Adres dostawy', {
            'fields': ('delivery_address',)
        }),
        ('Utylizacja', {
            'fields': ('utilized_at', 'utilized_dock')
        }),
        ('Statystyki', {
            'fields': ('days_in_storage',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make certain fields read-only on edit"""
        readonly = list(self.readonly_fields)
        if obj:  # Editing existing object
            readonly.extend(['tracking_number', 'status'])
        return readonly
