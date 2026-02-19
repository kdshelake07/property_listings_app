from django.conf import settings
from django.http import JsonResponse
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication


class APIJWTEnforcementMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.jwt_auth = JWTAuthentication()

    def __call__(self, request):
        path = request.path or ""
        if request.method == "OPTIONS":
            return self.get_response(request)

        api_prefix = getattr(settings, "API_JWT_PREFIX", "/api/v1/")
        if not path.startswith(api_prefix):
            return self.get_response(request)

        exempt_paths = set(getattr(settings, "API_JWT_EXEMPT_PATHS", []))
        if path in exempt_paths:
            return self.get_response(request)

        try:
            user_auth = self.jwt_auth.authenticate(request)
        except AuthenticationFailed as exc:
            return JsonResponse({"detail": str(exc)}, status=401)

        if user_auth is None:
            return JsonResponse(
                {"detail": "Authentication credentials were not provided."},
                status=401,
            )

        request.user, request.auth = user_auth
        return self.get_response(request)
