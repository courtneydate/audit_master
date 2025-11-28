from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
import json
from .models import FormTemplate, Audit, AuditPhoto
from clients.models import Client, Location, Equipment


@login_required
def audit_list_view(request):
    """
    List audits based on user type.
    - Admin: All audits
    - Field User: Their audits
    - Client User: Their client's audits
    """
    user = request.user

    if user.is_admin:
        audits = Audit.objects.all()
    elif user.is_field_user:
        audits = Audit.objects.filter(completed_by=user)
    elif user.is_client_user:
        if not user.client:
            messages.error(request, 'No client associated with your account.')
            return redirect('dashboard')
        audits = Audit.objects.filter(client=user.client)
    else:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    audits = audits.select_related(
        'client', 'form_template', 'location', 'equipment', 'completed_by'
    ).order_by('-created_at')

    context = {
        'audits': audits,
    }

    return render(request, 'audits/audit_list.html', context)


@login_required
def audit_detail_view(request, pk):
    """
    View audit details.
    """
    audit = get_object_or_404(Audit, pk=pk)
    user = request.user

    # Check permissions
    if user.is_admin:
        pass  # Admin can view all
    elif user.is_field_user:
        if audit.completed_by != user:
            messages.error(request, 'Access denied.')
            return redirect('audit_list')
    elif user.is_client_user:
        if not user.client or audit.client != user.client:
            messages.error(request, 'Access denied.')
            return redirect('audit_list')
    else:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    context = {
        'audit': audit,
    }

    return render(request, 'audits/audit_detail.html', context)


@login_required
def audit_create_view(request):
    """
    Create a new audit (field users only).
    """
    if not request.user.is_field_user:
        messages.error(request, 'Access denied. Field user privileges required.')
        return redirect('dashboard')

    if request.method == 'POST':
        form_template_id = request.POST.get('form_template')
        client_id = request.POST.get('client')
        location_id = request.POST.get('location')

        form_template = get_object_or_404(FormTemplate, pk=form_template_id, is_active=True)
        client = get_object_or_404(Client, pk=client_id, is_active=True)
        location = get_object_or_404(Location, pk=location_id, client=client, is_active=True)

        audit = Audit.objects.create(
            form_template=form_template,
            client=client,
            location=location,
            completed_by=request.user,
            status='DRAFT'
        )

        messages.success(request, 'Audit created successfully! All equipment at this location will be audited.')
        return redirect('audit_edit', pk=audit.pk)

    # GET request - show form
    context = {
        'form_templates': FormTemplate.objects.filter(is_active=True),
        'clients': Client.objects.filter(is_active=True),
    }

    return render(request, 'audits/audit_create.html', context)


@login_required
def audit_edit_view(request, pk):
    """
    Edit/complete an audit (field users only).
    """
    audit = get_object_or_404(Audit, pk=pk)

    if not request.user.is_field_user or audit.completed_by != request.user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.method == 'POST':
        # Update responses
        responses = {}
        for field in audit.form_template.form_fields:
            field_name = field.get('name')
            if field_name:
                responses[field_name] = request.POST.get(field_name, '')

        audit.responses = responses

        # Update status
        action = request.POST.get('action')
        if action == 'save':
            audit.status = 'DRAFT'
            messages.success(request, 'Audit saved as draft.')
        elif action == 'complete':
            audit.status = 'COMPLETED'
            audit.completed_at = timezone.now()
            messages.success(request, 'Audit completed successfully!')

        # Update notes
        audit.notes = request.POST.get('notes', '')
        audit.save()

        if action == 'complete':
            return redirect('audit_detail', pk=audit.pk)
        else:
            return redirect('audit_edit', pk=audit.pk)

    context = {
        'audit': audit,
    }

    return render(request, 'audits/audit_edit.html', context)


@login_required
def form_template_list_view(request):
    """
    List all form templates (admin only).
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    form_templates = FormTemplate.objects.all().order_by('-created_at')

    context = {
        'form_templates': form_templates,
    }

    return render(request, 'audits/form_template_list.html', context)


@login_required
def form_template_create_view(request):
    """
    Create a new form template with visual form builder (admin only).
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        show_equipment_list = request.POST.get('show_equipment_list') == 'on'
        form_fields_json = request.POST.get('form_fields', '[]')

        try:
            form_fields = json.loads(form_fields_json)

            form_template = FormTemplate.objects.create(
                name=name,
                description=description,
                form_fields=form_fields,
                show_equipment_list=show_equipment_list,
                created_by=request.user
            )

            messages.success(request, f'Form template "{name}" created successfully!')
            return redirect('form_template_list')

        except json.JSONDecodeError:
            messages.error(request, 'Invalid form fields data.')
        except Exception as e:
            messages.error(request, f'Error creating form template: {str(e)}')

    return render(request, 'audits/form_template_create.html')


@login_required
def form_template_edit_view(request, pk):
    """
    Edit an existing form template (admin only).
    """
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    form_template = get_object_or_404(FormTemplate, pk=pk)

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        show_equipment_list = request.POST.get('show_equipment_list') == 'on'
        form_fields_json = request.POST.get('form_fields', '[]')

        try:
            form_fields = json.loads(form_fields_json)

            form_template.name = name
            form_template.description = description
            form_template.form_fields = form_fields
            form_template.show_equipment_list = show_equipment_list
            form_template.save()

            messages.success(request, f'Form template "{name}" updated successfully!')
            return redirect('form_template_list')

        except json.JSONDecodeError:
            messages.error(request, 'Invalid form fields data.')
        except Exception as e:
            messages.error(request, f'Error updating form template: {str(e)}')

    context = {
        'form_template': form_template,
        'form_fields_json': json.dumps(form_template.form_fields),
    }

    return render(request, 'audits/form_template_edit.html', context)
