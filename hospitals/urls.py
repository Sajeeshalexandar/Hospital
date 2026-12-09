from django.urls import path
from . import views

urlpatterns = [
    path("hospitals/<int:pk>/website/", views.public_hospital_website, name="public_hospital_website"),

    # Super Admin - Hospital CRUD
    path("super-admin/hospitals/", views.hospital_list, name="hospital_list"),
    path("super-admin/hospitals/create/", views.hospital_create, name="hospital_create"),
    path("super-admin/hospitals/<int:pk>/", views.hospital_detail, name="hospital_detail"),
    path("super-admin/hospitals/<int:pk>/add-admin/", views.hospital_add_admin, name="hospital_add_admin"),
    path("super-admin/hospitals/<int:pk>/edit/", views.hospital_edit, name="hospital_edit"),
    path("super-admin/hospitals/<int:pk>/delete/", views.hospital_delete, name="hospital_delete"),
    path("super-admin/hospital-templates/<str:template_code>/demo/", views.super_admin_template_demo, name="super_admin_template_demo"),

    # Hospital Admin - My Hospital & Settings
    path("hospital-admin/my-hospital/", views.my_hospital_profile, name="my_hospital_profile"),
    path("hospital-admin/my-hospital/settings/", views.my_hospital_settings, name="my_hospital_settings"),
    path("hospital-admin/website-designs/", views.hospital_template_gallery, name="hospital_template_gallery"),
    path("hospital-admin/website-designs/<str:template_code>/preview/", views.hospital_template_preview, name="hospital_template_preview"),
]
