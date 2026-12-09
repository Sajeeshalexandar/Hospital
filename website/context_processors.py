PUBLIC_WEBSITE_URL_NAMES = {
    "landing",
    "book_appointment",
    "patient_portal",
    "doctors_directory",
    "services_view",
    "portals_gateway",
}


def website_theme(request):
    resolver_match = getattr(request, "resolver_match", None)
    if not resolver_match or resolver_match.url_name not in PUBLIC_WEBSITE_URL_NAMES:
        return {}

    template_code = request.session.get("website_theme_code")
    if not template_code:
        return {}

    from hospitals.models import HospitalTemplate

    template = HospitalTemplate.objects.filter(
        template_code=template_code,
        is_active=True,
    ).first()
    if not template:
        request.session.pop("website_theme_code", None)
        request.session.pop("website_theme_preview", None)
        return {}

    return {
        "website_theme": template,
        "website_theme_preview": request.session.get("website_theme_preview", False),
    }
