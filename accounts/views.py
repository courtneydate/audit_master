from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .models import User


@require_http_methods(["GET", "POST"])
def login_view(request):
    """
    Handle user login with email and password.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    """
    Handle user logout.
    """
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """
    Redirect users to their respective dashboards based on user type.
    """
    user = request.user

    if user.is_admin:
        return redirect('admin_dashboard')
    elif user.is_field_user:
        return redirect('field_dashboard')
    elif user.is_client_user:
        return redirect('client_dashboard')
    else:
        messages.warning(request, 'User type not recognized.')
        return redirect('login')


@login_required
def admin_dashboard_view(request):
    """
    Dashboard for admin users.
    Shows overview of clients, forms, and recent audits.
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    from clients.models import Client
    from audits.models import FormTemplate, Audit

    context = {
        'total_clients': Client.objects.filter(is_active=True).count(),
        'total_forms': FormTemplate.objects.filter(is_active=True).count(),
        'total_audits': Audit.objects.count(),
        'recent_audits': Audit.objects.select_related(
            'client', 'form_template', 'completed_by'
        ).order_by('-created_at')[:10],
    }

    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
def field_dashboard_view(request):
    """
    Dashboard for field users.
    Shows assigned audits and quick access to create new audits.
    """
    if not request.user.is_field_user:
        messages.error(request, 'Access denied. Field user privileges required.')
        return redirect('dashboard')

    from audits.models import Audit
    from clients.models import Client

    context = {
        'my_audits': Audit.objects.filter(
            completed_by=request.user
        ).select_related('client', 'form_template').order_by('-created_at')[:10],
        'total_clients': Client.objects.filter(is_active=True).count(),
        'draft_audits': Audit.objects.filter(
            completed_by=request.user, status='DRAFT'
        ).count(),
        'completed_audits': Audit.objects.filter(
            completed_by=request.user, status__in=['COMPLETED', 'REVIEWED']
        ).count(),
    }

    return render(request, 'accounts/field_dashboard.html', context)


@login_required
def client_dashboard_view(request):
    """
    Dashboard for client users.
    Shows their client's audits and statistics.
    """
    if not request.user.is_client_user:
        messages.error(request, 'Access denied. Client user privileges required.')
        return redirect('dashboard')

    if not request.user.client:
        messages.error(request, 'No client associated with your account.')
        return redirect('dashboard')

    from audits.models import Audit

    client = request.user.client
    client_audits = Audit.objects.filter(client=client).select_related(
        'form_template', 'location', 'equipment', 'completed_by'
    )

    context = {
        'client': client,
        'total_audits': client_audits.count(),
        'completed_audits': client_audits.filter(status='COMPLETED').count(),
        'recent_audits': client_audits.order_by('-created_at')[:10],
        'total_locations': client.locations.filter(is_active=True).count(),
        'total_equipment': client.equipment.filter(is_active=True).count(),
    }

    return render(request, 'accounts/client_dashboard.html', context)
