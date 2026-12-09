from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q

from accounts.decorators import superadmin_required, hospital_admin_required
from accounts.helpers import get_user_hospital
from memberships.models import HospitalMembership
from .models import Hospital, HospitalSettings, HospitalTemplate
from .forms import HospitalForm, HospitalSettingsForm, HospitalAdminCreateForm

User = get_user_model()


WEBSITE_TEMPLATE_CODES = {
    "MODERN_BLUE",
    "WELLNESS_GREEN",
    "PREMIUM_CARE",
    "COMMUNITY_HEALTH",
    "CHILDRENS_HOSPITAL",
}


# ══════════════════════════════════════════════════════════════════════════════
# SUPER ADMIN — Hospital CRUD
# ══════════════════════════════════════════════════════════════════════════════

@superadmin_required
def hospital_list(request):
    """Super Admin: list every hospital with search and status filter."""
    hospitals = Hospital.objects.select_related("template").all().order_by("-created_at")

    # Simple search by name, city, or registration number
    q = request.GET.get("q", "").strip()
    if q:
        hospitals = hospitals.filter(
            Q(name__icontains=q)
            | Q(city__icontains=q)
            | Q(registration_number__icontains=q)
        )

    # Filter by status
    status = request.GET.get("status", "")
    if status:
        hospitals = hospitals.filter(status=status)

    context = {
        "hospitals": hospitals,
        "q": q,
        "status_filter": status,
        "status_choices": Hospital.Status.choices,
        "total": Hospital.objects.count(),
    }
    return render(request, "super_admin/hospitals/list.html", context)


def _create_hospital_admin_user(hospital, admin_form):
    """Create a new User and assign them as HOSPITAL_ADMIN for the given hospital."""
    email = admin_form.cleaned_data["email"]
    user = User.objects.create_user(
        username=email,
        email=email,
        first_name=admin_form.cleaned_data["first_name"],
        last_name=admin_form.cleaned_data["last_name"],
        password=admin_form.cleaned_data["password"],
        is_active=True,
    )
    HospitalMembership.objects.create(
        user=user,
        hospital=hospital,
        role=HospitalMembership.Role.HOSPITAL_ADMIN,
        is_active=True,
    )
    return user


@superadmin_required
def hospital_create(request):
    """Super Admin: create a new hospital, its settings, and optionally its Hospital Admin."""
    form = HospitalForm(request.POST or None)
    create_admin = request.POST.get("create_admin") == "on"
    admin_form = HospitalAdminCreateForm(
        request.POST if create_admin else None,
        prefix="admin",
    )

    if request.method == "POST":
        form_valid = form.is_valid()
        admin_valid = admin_form.is_valid() if create_admin else True

        if form_valid and admin_valid:
            with transaction.atomic():
                hospital = form.save()
                # Always auto-create a HospitalSettings row so Hospital Admins
                # can edit settings without a DoesNotExist crash.
                HospitalSettings.objects.get_or_create(hospital=hospital)

                if create_admin:
                    admin_user = _create_hospital_admin_user(hospital, admin_form)
                    messages.success(
                        request,
                        f"Hospital '{hospital.name}' created successfully and Hospital Admin '{admin_user.email}' assigned.",
                    )
                else:
                    messages.success(
                        request,
                        f"Hospital '{hospital.name}' created successfully.",
                    )
            return redirect("hospital_list")
        else:
            messages.error(request, "Please fix the errors below.")

    context = {
        "form": form,
        "admin_form": admin_form,
        "create_admin": create_admin,
        "action": "Create",
    }
    return render(request, "super_admin/hospitals/form.html", context)


@superadmin_required
def hospital_add_admin(request, pk):
    """Super Admin: create and assign a new Hospital Admin to an existing hospital."""
    hospital = get_object_or_404(Hospital, pk=pk)
    if request.method != "POST":
        return redirect("hospital_detail", pk=pk)

    admin_form = HospitalAdminCreateForm(request.POST, prefix="admin")
    if admin_form.is_valid():
        with transaction.atomic():
            admin_user = _create_hospital_admin_user(hospital, admin_form)
        messages.success(
            request,
            f"Hospital Admin '{admin_user.email}' added to '{hospital.name}'.",
        )
        return redirect("hospital_detail", pk=pk)

    settings_obj = getattr(hospital, "settings", None)
    subscriptions = hospital.subscriptions.select_related("plan").order_by("-start_date")
    memberships = hospital.memberships.select_related("user").order_by("role")
    messages.error(request, "Please fix the Hospital Admin details below.")
    return render(
        request,
        "super_admin/hospitals/detail.html",
        {
            "hospital": hospital,
            "settings_obj": settings_obj,
            "subscriptions": subscriptions,
            "memberships": memberships,
            "admin_form": admin_form,
            "open_admin_modal": True,
        },
    )


@superadmin_required
def hospital_detail(request, pk):
    """Super Admin: read-only overview of a single hospital."""
    hospital = get_object_or_404(Hospital, pk=pk)
    settings_obj = getattr(hospital, "settings", None)
    subscriptions = hospital.subscriptions.select_related("plan").order_by("-start_date")
    memberships   = hospital.memberships.select_related("user").order_by("role")

    context = {
        "hospital": hospital,
        "settings_obj": settings_obj,
        "subscriptions": subscriptions,
        "memberships": memberships,
    }
    return render(request, "super_admin/hospitals/detail.html", context)


@superadmin_required
def hospital_edit(request, pk):
    """Super Admin: edit an existing hospital."""
    hospital = get_object_or_404(Hospital, pk=pk)
    form = HospitalForm(request.POST or None, instance=hospital)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, f"Hospital '{hospital.name}' updated.")
            return redirect("hospital_detail", pk=pk)
        else:
            messages.error(request, "Please fix the errors below.")

    context = {"form": form, "action": "Edit", "hospital": hospital}
    return render(request, "super_admin/hospitals/form.html", context)


@superadmin_required
def hospital_delete(request, pk):
    """
    Super Admin: delete a hospital.
    Only accepts POST requests (form with CSRF token).
    GET requests show a confirmation page.
    """
    hospital = get_object_or_404(Hospital, pk=pk)

    if request.method == "POST":
        name = hospital.name
        hospital.delete()
        messages.success(request, f"Hospital '{name}' has been deleted.")
        return redirect("hospital_list")

    # GET: show confirmation
    context = {"hospital": hospital}
    return render(request, "super_admin/hospitals/confirm_delete.html", context)


@superadmin_required
def super_admin_template_demo(request, template_code):
    template = get_object_or_404(
        HospitalTemplate,
        template_code=template_code,
        is_active=True,
    )
    if template_code not in WEBSITE_TEMPLATE_CODES:
        raise Http404("Website design preview not found.")

    request.session["website_theme_code"] = template.template_code
    request.session["website_theme_preview"] = True
    return redirect("landing")


# ══════════════════════════════════════════════════════════════════════════════
# HOSPITAL ADMIN — View & Edit their own hospital
# ══════════════════════════════════════════════════════════════════════════════

@hospital_admin_required
def my_hospital_profile(request):
    """
    Hospital Admin: view their own hospital's profile.
    Hospital is read from the DB — never from a URL or form field.
    """
    hospital = get_user_hospital(request.user)
    if not hospital:
        messages.error(request, "No hospital associated with your account.")
        return redirect("hospital_admin_login")

    settings_obj = getattr(hospital, "settings", None)
    departments  = hospital.departments.filter(is_active=True).order_by("name")

    context = {
        "hospital": hospital,
        "settings_obj": settings_obj,
        "departments": departments,
    }
    return render(request, "hospital_admin/my_hospital.html", context)


@hospital_admin_required
def my_hospital_settings(request):
    """
    Hospital Admin: edit their hospital's operational settings.
    They can ONLY edit settings — not the core Hospital record.
    """
    hospital = get_user_hospital(request.user)
    if not hospital:
        messages.error(request, "No hospital associated with your account.")
        return redirect("hospital_admin_login")

    # get_or_create protects against missing settings row
    settings_obj, _ = HospitalSettings.objects.get_or_create(hospital=hospital)
    form = HospitalSettingsForm(request.POST or None, instance=settings_obj)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Hospital settings updated successfully.")
            return redirect("my_hospital_profile")
        else:
            messages.error(request, "Please fix the errors below.")

    context = {"form": form, "hospital": hospital}
    return render(request, "hospital_admin/my_hospital_settings.html", context)


@hospital_admin_required
def hospital_template_gallery(request):
    hospital = get_user_hospital(request.user)
    if not hospital:
        messages.error(request, "No hospital associated with your account.")
        return redirect("hospital_admin_login")

    templates = HospitalTemplate.objects.filter(
        is_active=True,
        template_code__in=WEBSITE_TEMPLATE_CODES,
    ).order_by("name")
    if request.method == "POST":
        template = templates.filter(pk=request.POST.get("template")).first()
        if not template:
            messages.error(request, "Please select an available website design.")
            return redirect("hospital_template_gallery")
        hospital.template = template
        hospital.save(update_fields=["template", "updated_at"])
        messages.success(request, f"{template.name} is now your website design.")
        return redirect("hospital_template_gallery")

    return render(
        request,
        "hospital_admin/website_templates.html",
        {"hospital": hospital, "templates": templates},
    )


@hospital_admin_required
def hospital_template_preview(request, template_code):
    template = get_object_or_404(
        HospitalTemplate,
        template_code=template_code,
        is_active=True,
    )
    if template_code not in WEBSITE_TEMPLATE_CODES:
        raise Http404("Website design preview not found.")

    hospital = get_user_hospital(request.user)
    if not hospital:
        messages.error(request, "No hospital associated with your account.")
        return redirect("hospital_admin_login")

    request.session["website_theme_code"] = template.template_code
    request.session["website_theme_preview"] = True
    return redirect("landing")


def public_hospital_website(request, pk):
    hospital = get_object_or_404(
        Hospital.objects.select_related("template"),
        pk=pk,
        status=Hospital.Status.ACTIVE,
    )
    template = hospital.template
    if not template or template.template_code not in WEBSITE_TEMPLATE_CODES:
        template = get_object_or_404(
            HospitalTemplate,
            template_code="MODERN_BLUE",
            is_active=True,
        )
    request.session["website_theme_code"] = template.template_code
    request.session["website_theme_preview"] = False
    return redirect("landing")
