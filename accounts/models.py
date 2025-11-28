from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """
    Custom user manager for email-based authentication.
    """
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model with three user types:
    - Administration: Can create clients and forms
    - Field Users: Can fill in forms/complete audits for any client
    - Client Users: Can view their own client data and statistics

    Uses email as the username field for authentication.
    """

    class UserType(models.TextChoices):
        ADMIN = 'ADMIN', 'Administration'
        FIELD_USER = 'FIELD', 'Field User'
        CLIENT_USER = 'CLIENT', 'Client User'

    # Override email to make it unique and required
    email = models.EmailField(unique=True)

    # Make username optional since we're using email as username
    username = models.CharField(max_length=150, blank=True, null=True)

    user_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.FIELD_USER,
    )

    phone_number = models.CharField(max_length=20, blank=True, null=True)

    # Client users will be associated with a specific client
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='users',
        help_text='Required for Client User type'
    )

    # Use custom manager for email-based authentication
    objects = UserManager()

    # Use email as the username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        ordering = ['email']

    def __str__(self):
        return f"{self.email} ({self.get_user_type_display()})"

    @property
    def is_admin(self):
        return self.user_type == self.UserType.ADMIN

    @property
    def is_field_user(self):
        return self.user_type == self.UserType.FIELD_USER

    @property
    def is_client_user(self):
        return self.user_type == self.UserType.CLIENT_USER
