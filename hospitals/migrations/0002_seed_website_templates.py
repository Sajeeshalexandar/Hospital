from django.db import migrations


DEFAULT_TEMPLATE = (
    "MODERN_BLUE",
    "Modern Medical Blue",
    "Professional blue design for hospitals and clinical institutes.",
)

WEBSITE_TEMPLATES = [
    (
        "WELLNESS_GREEN",
        "Wellness & Nature",
        "A fresh, welcoming design focused on prevention and whole-person wellness.",
    ),
    (
        "PREMIUM_CARE",
        "Premium Care",
        "An elegant, editorial design for specialist and private care providers.",
    ),
    (
        "COMMUNITY_HEALTH",
        "Community Health",
        "A practical, people-first design for local hospitals and community services.",
    ),
    (
        "CHILDRENS_HOSPITAL",
        "Children's Hospital",
        "A playful, family-friendly design for pediatric and maternity care.",
    ),
]


def create_website_templates(apps, schema_editor):
    HospitalTemplate = apps.get_model("hospitals", "HospitalTemplate")
    for code, name, description in [DEFAULT_TEMPLATE] + WEBSITE_TEMPLATES:
        HospitalTemplate.objects.get_or_create(
            template_code=code,
            defaults={
                "name": name,
                "description": description,
                "is_active": True,
            },
        )


def remove_website_templates(apps, schema_editor):
    HospitalTemplate = apps.get_model("hospitals", "HospitalTemplate")
    HospitalTemplate.objects.filter(
        template_code__in=[code for code, _, _ in WEBSITE_TEMPLATES]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("hospitals", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_website_templates, remove_website_templates),
    ]
