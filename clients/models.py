from django.db import models
from django.core.validators import EmailValidator


class Client(models.Model):
    """
    Represents a client organization that requires auditing services.
    Client users are associated with a specific client.
    """
    name = models.CharField(max_length=255, unique=True)
    contact_email = models.EmailField(validators=[EmailValidator()])
    contact_phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def total_locations(self):
        return self.locations.count()

    @property
    def total_equipment(self):
        return self.equipment.count()


class Location(models.Model):
    """
    Represents a physical location belonging to a client.
    Each client can have multiple locations that need auditing.
    All audits are performed at a location.
    """
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='locations'
    )
    name = models.CharField(max_length=255)
    address = models.TextField()
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Latitude coordinate (e.g., 40.712776)'
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Longitude coordinate (e.g., -74.005974)'
    )
    location_description = models.TextField(
        blank=True,
        help_text='Specific location details (e.g., "In the cupboard under the stairs")'
    )
    contact_person = models.CharField(max_length=255, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['client', 'name']
        unique_together = ['client', 'name']

    def __str__(self):
        return f"{self.client.name} - {self.name}"


class Equipment(models.Model):
    """
    Represents equipment that needs auditing.
    Equipment must be linked to a specific location.
    When an audit is performed at a location, all equipment at that location is included.
    """
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='equipment'
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='equipment',
        help_text='Equipment must be assigned to a location'
    )
    name = models.CharField(max_length=255)
    serial_number = models.CharField(max_length=100, blank=True)
    model_number = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Latitude coordinate (e.g., 40.712776)'
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Longitude coordinate (e.g., -74.005974)'
    )
    location_description = models.TextField(
        blank=True,
        help_text='Specific location details (e.g., "In the cupboard under the stairs")'
    )
    installation_date = models.DateField(null=True, blank=True)
    last_audit_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['client', 'name']
        verbose_name_plural = 'Equipment'

    def __str__(self):
        return f"{self.client.name} - {self.name}"
