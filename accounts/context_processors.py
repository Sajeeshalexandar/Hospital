from accounts.helpers import get_user_role


def user_role_context(request):
    """Expose the authenticated user's active hospital role once per request."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {"user_role": None}
    if user.is_superuser:
        return {"user_role": "SUPER_ADMIN"}
    if not hasattr(request, "_cached_user_role"):
        request._cached_user_role = get_user_role(user)
    return {"user_role": request._cached_user_role}
