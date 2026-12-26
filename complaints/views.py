from .utils import send_notification_email
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status as drf_status

from .models import Complaint, ComplaintUpdate, Category
from .forms import RegisterForm, ComplaintForm, ResolutionForm
from .serializers import ComplaintSerializer


def home(request):
    query = request.GET.get('tracking_id', '').strip()
    tracked_complaint = None
    if query:
        tracked_complaint = Complaint.objects.filter(tracking_id__iexact=query).first()
        if not tracked_complaint:
            messages.error(request, f"No complaint found with Tracking ID: {query}")
    return render(request, 'complaints/home.html', {
        'tracked_complaint': tracked_complaint,
        'query': query
    })


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            # 1. Welcome Email
            send_notification_email(
                subject="Welcome to ResolveHub!",
                message=(
                    f"Hi {user.username},\n\n"
                    f"Your account has been created successfully on ResolveHub.\n"
                    f"You can now submit complaints and track their status in real time.\n\n"
                    f"Regards,\nResolveHub Team"
                ),
                recipient_email=user.email,
            )

            messages.success(request, "Account created successfully!")
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'complaints/register.html', {'form': form})


@login_required
def dashboard(request):
    complaints_list = Complaint.objects.filter(user=request.user).order_by('-created_at')
    paginator = Paginator(complaints_list, 5)  # 5 complaints per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    stats = {
        'total': complaints_list.count(),
        'pending': complaints_list.filter(status='Pending').count(),
        'in_progress': complaints_list.filter(status='In Progress').count(),
        'resolved': complaints_list.filter(status='Resolved').count(),
    }
    return render(request, 'complaints/dashboard.html', {'page_obj': page_obj, 'stats': stats})


@login_required
def create_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()

            # 2. Complaint Confirmation Email
            send_notification_email(
                subject=f"Complaint Registered - {complaint.tracking_id}",
                message=(
                    f"Hi {request.user.username},\n\n"
                    f"Your complaint has been registered successfully.\n\n"
                    f"Tracking ID: {complaint.tracking_id}\n"
                    f"Title: {complaint.title}\n"
                    f"Status: {complaint.status}\n\n"
                    f"You can track your complaint anytime using your Tracking ID.\n\n"
                    f"Regards,\nResolveHub Team"
                ),
                recipient_email=request.user.email,
            )

            messages.success(request, f"Complaint registered! Tracking ID: {complaint.tracking_id}")
            return redirect('dashboard')
    else:
        form = ComplaintForm()
    return render(request, 'complaints/complaint_form.html', {'form': form, 'title': 'Register Complaint'})


@login_required
def complaint_detail(request, tracking_id):
    complaint = get_object_or_404(Complaint, tracking_id=tracking_id)
    if complaint.user != request.user and not request.user.is_staff:
        messages.error(request, "You are not authorized to view this complaint.")
        return redirect('dashboard')
    updates = complaint.updates.all().order_by('-timestamp')
    return render(request, 'complaints/complaint_detail.html', {'complaint': complaint, 'updates': updates})


@login_required
def edit_complaint(request, tracking_id):
    complaint = get_object_or_404(Complaint, tracking_id=tracking_id, user=request.user)
    if complaint.status != 'Pending':
        messages.warning(request, "Only Pending complaints can be edited.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES, instance=complaint)
        if form.is_valid():
            updated_complaint = form.save()

            # 3. Complaint Edited Confirmation Email
            send_notification_email(
                subject=f"Complaint Updated - {updated_complaint.tracking_id}",
                message=(
                    f"Hi {request.user.username},\n\n"
                    f"Your complaint '{updated_complaint.title}' ({updated_complaint.tracking_id}) "
                    f"has been updated successfully.\n\n"
                    f"Regards,\nResolveHub Team"
                ),
                recipient_email=request.user.email,
            )

            messages.success(request, "Complaint updated successfully!")
            return redirect('dashboard')
    else:
        form = ComplaintForm(instance=complaint)
    return render(request, 'complaints/complaint_form.html', {'form': form, 'title': 'Edit Complaint'})


@login_required
def delete_complaint(request, tracking_id):
    complaint = get_object_or_404(Complaint, tracking_id=tracking_id, user=request.user)
    if complaint.status == 'Pending':
        title = complaint.title
        tid = complaint.tracking_id
        complaint.delete()

        # 4. Complaint Deleted Confirmation Email
        send_notification_email(
            subject=f"Complaint Deleted - {tid}",
            message=(
                f"Hi {request.user.username},\n\n"
                f"Your complaint '{title}' ({tid}) has been deleted from ResolveHub.\n\n"
                f"Regards,\nResolveHub Team"
            ),
            recipient_email=request.user.email,
        )

        messages.success(request, "Complaint deleted.")
    else:
        messages.error(request, "Cannot delete a complaint that is already being processed.")
    return redirect('dashboard')


# --- Staff / Officer Panel ---
@user_passes_test(lambda u: u.is_staff)
def staff_dashboard(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')

    complaints = Complaint.objects.all().order_by('-created_at')
    if q:
        complaints = complaints.filter(
            Q(tracking_id__icontains=q) | Q(title__icontains=q) | Q(user__username__icontains=q)
        )
    if status_filter:
        complaints = complaints.filter(status=status_filter)

    paginator = Paginator(complaints, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'complaints/staff_dashboard.html', {
        'page_obj': page_obj, 'q': q, 'status_filter': status_filter
    })


@user_passes_test(lambda u: u.is_staff)
def resolve_complaint(request, tracking_id):
    complaint = get_object_or_404(Complaint, tracking_id=tracking_id)
    if request.method == 'POST':
        form = ResolutionForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.complaint = complaint
            update.updated_by = request.user
            update.save()

            complaint.status = update.status
            complaint.save()

            # Safely fetch remarks/comment field
            remark_text = (
                getattr(update, 'remarks', None)
                or getattr(update, 'remark', None)
                or getattr(update, 'comment', None)
                or getattr(update, 'notes', None)
                or 'No additional remarks.'
            )

            # 5. Staff Status Update Email
            send_notification_email(
                subject=f"Status Update: {complaint.tracking_id} is now {complaint.status}",
                message=(
                    f"Hi {complaint.user.username},\n\n"
                    f"There is a new update on your complaint.\n\n"
                    f"Tracking ID: {complaint.tracking_id}\n"
                    f"Title: {complaint.title}\n"
                    f"New Status: {complaint.status}\n"
                    f"Officer Remarks: {remark_text}\n\n"
                    f"Regards,\nResolveHub Team"
                ),
                recipient_email=complaint.user.email,
            )

            messages.success(request, f"{complaint.tracking_id} updated to {complaint.status}.")
            return redirect('staff_dashboard')
    else:
        form = ResolutionForm(initial={'status': complaint.status})
    return render(request, 'complaints/resolve_complaint.html', {'complaint': complaint, 'form': form})


# --- REST API Endpoint (DRF) ---
@api_view(['GET'])
def api_track_complaint(request, tracking_id):
    complaint = Complaint.objects.filter(tracking_id__iexact=tracking_id).first()
    if not complaint:
        return Response({'error': 'Complaint not found'}, status=drf_status.HTTP_404_NOT_FOUND)
    serializer = ComplaintSerializer(complaint)
    return Response(serializer.data)