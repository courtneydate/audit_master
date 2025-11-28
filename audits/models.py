from django.db import models
from django.conf import settings


class FormTemplate(models.Model):
    """
    Form templates created by admin users.
    These define the structure of audits that field users will complete.
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    # JSON field to store dynamic form fields structure
    # Example: [{"name": "field1", "type": "text", "label": "Field 1", "required": true}, ...]
    form_fields = models.JSONField(
        default=list,
        help_text='JSON structure defining form fields'
    )

    show_equipment_list = models.BooleanField(
        default=True,
        help_text='Show list of equipment at the location at the bottom of the form'
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_forms'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Audit(models.Model):
    """
    Represents a completed or in-progress audit.
    Field users fill these out for clients based on form templates.
    Audits are always performed at a specific location.
    All equipment at the location is included in the audit.
    """

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        COMPLETED = 'COMPLETED', 'Completed'
        REVIEWED = 'REVIEWED', 'Reviewed'

    form_template = models.ForeignKey(
        FormTemplate,
        on_delete=models.PROTECT,
        related_name='audits'
    )
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.CASCADE,
        related_name='audits'
    )
    location = models.ForeignKey(
        'clients.Location',
        on_delete=models.CASCADE,
        related_name='audits',
        help_text='Audits are always performed at a specific location'
    )

    # Field user who completes the audit
    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='completed_audits'
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT
    )

    # JSON field to store form responses
    # Example: {"field1": "value1", "field2": "value2", ...}
    responses = models.JSONField(
        default=dict,
        help_text='JSON structure storing form field responses'
    )

    notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.form_template.name} - {self.client.name} ({self.get_status_display()})"

    @property
    def is_completed(self):
        return self.status in [self.Status.COMPLETED, self.Status.REVIEWED]

    @property
    def equipment_at_location(self):
        """
        Returns all equipment at the audit's location.
        All equipment at the location is included in the audit.
        """
        return self.location.equipment.filter(is_active=True)


class AuditPhoto(models.Model):
    """
    Stores photos uploaded during audits.
    Photos are linked to specific audit responses.
    """
    audit = models.ForeignKey(
        Audit,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    field_name = models.CharField(
        max_length=255,
        help_text='Name of the form field this photo belongs to'
    )
    photo = models.ImageField(
        upload_to='audit_photos/%Y/%m/%d/',
        help_text='Uploaded photo'
    )
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at']

    def __str__(self):
        return f"Photo for {self.audit} - {self.field_name}"
