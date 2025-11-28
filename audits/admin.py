from django.contrib import admin
from django.utils.html import format_html
from .models import FormTemplate, Audit


@admin.register(FormTemplate)
class FormTemplateAdmin(admin.ModelAdmin):
    """
    Admin interface for FormTemplate model.
    """
    list_display = ['name', 'created_by', 'is_active', 'created_at', 'audits_count']
    list_filter = ['is_active', 'created_at', 'created_by']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['created_by']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'created_by')
        }),
        ('Form Structure', {
            'fields': ('form_fields',),
            'description': 'JSON structure defining form fields. Example: [{"name": "field1", "type": "text", "label": "Field 1", "required": true}]'
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def audits_count(self, obj):
        """Display count of audits using this template."""
        count = obj.audits.count()
        return count
    audits_count.short_description = 'Audits'


@admin.register(Audit)
class AuditAdmin(admin.ModelAdmin):
    """
    Admin interface for Audit model.
    """
    list_display = ['id', 'form_template', 'client', 'location', 'completed_by', 'status', 'completed_at', 'created_at']
    list_filter = ['status', 'created_at', 'completed_at', 'client', 'form_template']
    search_fields = ['client__name', 'location__name', 'completed_by__email', 'notes']
    autocomplete_fields = ['form_template', 'client', 'location', 'completed_by']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'completed_at'

    fieldsets = (
        ('Audit Information', {
            'fields': ('form_template', 'client', 'location'),
            'description': 'All equipment at the selected location will be included in this audit.'
        }),
        ('Completion Details', {
            'fields': ('completed_by', 'status', 'completed_at')
        }),
        ('Responses', {
            'fields': ('responses',),
            'description': 'JSON structure storing form field responses. Example: {"field1": "value1", "field2": "value2"}'
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('form_template', 'client', 'location', 'completed_by')
