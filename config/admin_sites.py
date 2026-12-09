"""
Custom Django AdminSite definitions for role-based admin panels.

Provides separate admin panels with dedicated URL endpoints:
- /admin/super/         -> Super Admin panel (global multi-tenant)
- /admin/hospital/      -> Hospital Admin panel (strictly tenant-scoped)
- /admin/doctor/        -> Doctor Admin panel (strictly tenant-scoped)
- /admin/receptionist/  -> Receptionist Admin panel (strictly tenant-scoped)
"""

from django.contrib import admin
from django.contrib.admin import AdminSite
from django.apps import apps


class TenantScopedModelAdmin(admin.ModelAdmin):
    """Enforce strict hospital-level tenant isolation in role-specific AdminSites."""

    hospital_lookup = "hospital"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        from accounts.helpers import get_user_hospital

        hospital = get_user_hospital(request.user)
        if not hospital:
            return qs.none()
        return qs.filter(**{self.hospital_lookup: hospital})

    def has_module_permission(self, request):
        return self.admin_site.has_permission(request)

    def has_view_permission(self, request, obj=None):
        return self.admin_site.has_permission(request)

    def has_add_permission(self, request):
        return self.admin_site.has_permission(request)

    def has_change_permission(self, request, obj=None):
        if not self.admin_site.has_permission(request):
            return False
        if obj is None or request.user.is_superuser:
            return True
        from accounts.helpers import get_user_hospital

        hospital = get_user_hospital(request.user)
        if not hospital:
            return False
        return self.get_queryset(request).filter(pk=obj.pk).exists()

    def has_delete_permission(self, request, obj=None):
        return self.has_change_permission(request, obj=obj)


class BaseRoleAdminSite(AdminSite):
    """Base AdminSite allowing models to register and customizing role permissions."""

    def register_all(self):
        """Auto-register models robustly without crashing on duplicates."""
        for model in apps.get_models():
            try:
                self.register(model)
            except Exception:
                pass


class SuperAdminSite(BaseRoleAdminSite):
    site_header = "MediSaaS Super Admin Control Center"
    site_title = "Super Admin"
    index_title = "Platform & Global Multi-Tenant Administration"

    def has_permission(self, request):
        return request.user.is_active and (request.user.is_superuser or request.user.is_staff)


class HospitalAdminSite(BaseRoleAdminSite):
    site_header = "MediSaaS Hospital Administrator Panel"
    site_title = "Hospital Admin"
    index_title = "Hospital Administration & Resource Management"

    def has_permission(self, request):
        if not request.user.is_active or not request.user.is_authenticated:
            return False
        if request.user.is_superuser or request.user.is_staff:
            return True
        from accounts.helpers import get_user_role
        return get_user_role(request.user) == "HOSPITAL_ADMIN"


class DoctorAdminSite(BaseRoleAdminSite):
    site_header = "MediSaaS Doctor Clinical Workspace"
    site_title = "Doctor Admin"
    index_title = "Clinical Records, Consultations & Prescriptions"

    def has_permission(self, request):
        if not request.user.is_active or not request.user.is_authenticated:
            return False
        if request.user.is_superuser or request.user.is_staff:
            return True
        from accounts.helpers import get_user_role
        return get_user_role(request.user) == "DOCTOR"


class ReceptionistAdminSite(BaseRoleAdminSite):
    site_header = "MediSaaS Receptionist Desk & Front Office"
    site_title = "Receptionist Admin"
    index_title = "Front Desk, Patient Admissions & Appointments"

    def has_permission(self, request):
        if not request.user.is_active or not request.user.is_authenticated:
            return False
        if request.user.is_superuser or request.user.is_staff:
            return True
        from accounts.helpers import get_user_role
        return get_user_role(request.user) in ["RECEPTIONIST", "STAFF"]


super_admin_site = SuperAdminSite(name='super_admin')
hospital_admin_site = HospitalAdminSite(name='hospital_admin')
doctor_admin_site = DoctorAdminSite(name='doctor_admin')
receptionist_admin_site = ReceptionistAdminSite(name='receptionist_admin')

# Super Admin gets global access to all models
super_admin_site.register_all()


def _register_tenant_models(site, model_specs):
    for model_label, lookup in model_specs:
        try:
            model = apps.get_model(model_label)
            admin_cls = type(
                f"{model.__name__}ScopedAdmin",
                (TenantScopedModelAdmin,),
                {"hospital_lookup": lookup},
            )
            site.register(model, admin_cls)
        except Exception:
            pass


_register_tenant_models(
    hospital_admin_site,
    [
        ("departments.Department", "hospital"),
        ("doctors.DoctorProfile", "hospital"),
        ("staff.StaffProfile", "hospital"),
        ("patients.PatientProfile", "hospital"),
        ("appointments.Appointment", "hospital"),
        ("medical_records.MedicalRecord", "hospital"),
        ("prescriptions.Prescription", "hospital"),
        ("laboratory.LabTestOrder", "hospital"),
        ("laboratory.LabReport", "hospital"),
        ("billing.Invoice", "hospital"),
        ("billing.Payment", "invoice__hospital"),
        ("audit_logs.AuditLog", "hospital"),
    ],
)

_register_tenant_models(
    doctor_admin_site,
    [
        ("appointments.Appointment", "hospital"),
        ("patients.PatientProfile", "hospital"),
        ("medical_records.MedicalRecord", "hospital"),
        ("prescriptions.Prescription", "hospital"),
        ("laboratory.LabTestOrder", "hospital"),
        ("laboratory.LabReport", "hospital"),
    ],
)

_register_tenant_models(
    receptionist_admin_site,
    [
        ("patients.PatientProfile", "hospital"),
        ("appointments.Appointment", "hospital"),
        ("billing.Invoice", "hospital"),
        ("billing.Payment", "invoice__hospital"),
    ],
)
