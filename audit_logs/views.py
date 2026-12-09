from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Q
from accounts.decorators import ROLE_LOGIN_URLS
from accounts.helpers import get_user_hospital, get_user_role
from .models import AuditLog


def audit_log_list(request):
    """View security and transactional audit trail for the hospital or platform."""
    if not request.user.is_authenticated:
        return redirect(ROLE_LOGIN_URLS["HOSPITAL_ADMIN"])

    role = get_user_role(request.user)
    if not request.user.is_superuser and role != "HOSPITAL_ADMIN":
        messages.error(request, "You do not have permission to access this page.")
        return redirect(ROLE_LOGIN_URLS["HOSPITAL_ADMIN"])

    hospital = get_user_hospital(request.user)
    if request.user.is_superuser:
        logs = AuditLog.objects.select_related("actor", "hospital").all().order_by("-created_at")
    else:
        logs = AuditLog.objects.select_related("actor", "hospital").filter(hospital=hospital).order_by("-created_at")

    q = request.GET.get("q", "").strip()
    action = request.GET.get("action", "")

    if q:
        logs = logs.filter(
            Q(description__icontains=q)
            | Q(entity_type__icontains=q)
            | Q(actor__email__icontains=q)
        )

    if action:
        logs = logs.filter(action=action)

    context = {
        "logs": logs[:100], # Show latest 100 entries
        "hospital": hospital,
        "q": q,
        "action_filter": action,
    }
    return render(request, "audit_logs/list.html", context)
