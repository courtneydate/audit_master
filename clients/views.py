from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Client, Location, Equipment


@login_required
def client_list_view(request):
    """
    List all clients (admin only).
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    search_query = request.GET.get('search', '')

    clients = Client.objects.all()

    if search_query:
        clients = clients.filter(
            Q(name__icontains=search_query) |
            Q(contact_email__icontains=search_query)
        )

    clients = clients.order_by('name')

    context = {
        'clients': clients,
        'search_query': search_query,
    }

    return render(request, 'clients/client_list.html', context)


@login_required
def client_detail_view(request, pk):
    """
    View client details with locations and equipment.
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    client = get_object_or_404(Client, pk=pk)

    context = {
        'client': client,
        'locations': client.locations.all().order_by('name'),
        'equipment': client.equipment.all().order_by('name'),
    }

    return render(request, 'clients/client_detail.html', context)


@login_required
def location_list_view(request, client_pk):
    """
    List all locations for a specific client.
    """
    client = get_object_or_404(Client, pk=client_pk)

    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    locations = client.locations.all().order_by('name')

    context = {
        'client': client,
        'locations': locations,
    }

    return render(request, 'clients/location_list.html', context)


@login_required
def equipment_list_view(request, client_pk):
    """
    List all equipment for a specific client.
    """
    client = get_object_or_404(Client, pk=client_pk)

    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    equipment = client.equipment.all().order_by('name')

    context = {
        'client': client,
        'equipment': equipment,
    }

    return render(request, 'clients/equipment_list.html', context)


@login_required
def get_client_locations_json(request, client_pk):
    """
    API endpoint to get locations for a specific client as JSON.
    Used for dynamic dropdown population.
    """
    client = get_object_or_404(Client, pk=client_pk, is_active=True)

    locations = client.locations.filter(is_active=True).order_by('name').values('id', 'name')

    return JsonResponse({
        'locations': list(locations)
    })
