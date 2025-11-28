from django.contrib import admin
from .models import Client, Location, Equipment


class LocationInline(admin.TabularInline):
    """
    Inline admin for managing locations within client admin.
    """
    model = Location
    extra = 1
    fields = ['name', 'address', 'contact_person', 'contact_phone', 'is_active']


class EquipmentInline(admin.TabularInline):
    """
    Inline admin for managing equipment within client admin.
    """
    model = Equipment
    extra = 1
    fields = ['name', 'serial_number', 'category', 'location', 'is_active']
    autocomplete_fields = ['location']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    """
    Admin interface for Client model with inline locations and equipment.
    """
    list_display = ['name', 'contact_email', 'contact_phone', 'total_locations', 'total_equipment', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'contact_email']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'contact_email', 'contact_phone', 'address')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [LocationInline, EquipmentInline]


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """
    Admin interface for Location model.
    """
    list_display = ['name', 'client', 'contact_person', 'contact_phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'client']
    search_fields = ['name', 'client__name', 'address', 'contact_person']
    autocomplete_fields = ['client']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Basic Information', {
            'fields': ('client', 'name', 'address')
        }),
        ('Geographic Coordinates', {
            'fields': ('latitude', 'longitude', 'location_description')
        }),
        ('Contact Information', {
            'fields': ('contact_person', 'contact_phone')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    """
    Admin interface for Equipment model.
    """
    list_display = ['name', 'client', 'location', 'serial_number', 'category', 'last_audit_date', 'is_active']
    list_filter = ['is_active', 'category', 'created_at', 'client']
    search_fields = ['name', 'serial_number', 'model_number', 'client__name']
    autocomplete_fields = ['client', 'location']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'last_audit_date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('client', 'location', 'name', 'category')
        }),
        ('Details', {
            'fields': ('serial_number', 'model_number', 'installation_date', 'last_audit_date')
        }),
        ('Geographic Coordinates', {
            'fields': ('latitude', 'longitude', 'location_description')
        }),
        ('Additional Information', {
            'fields': ('notes', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
