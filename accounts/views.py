from django.contrib import auth, messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from contacts.models import Contact
from listings.models import Listing
from realtors.models import Realtor

from .models import UserProfile

ALLOWED_REGISTRATION_ROLES = {
    UserProfile.ROLE_USER,
    UserProfile.ROLE_AGENT,
    UserProfile.ROLE_DEVELOPER,
}


def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user, defaults={"role": UserProfile.ROLE_USER}
    )
    return profile


def dashboard_name_for_role(role):
    if role == UserProfile.ROLE_AGENT:
        return "agent_dashboard"
    if role == UserProfile.ROLE_DEVELOPER:
        return "developer_dashboard"
    return "dashboard"


def redirect_if_authenticated(request):
    if not request.user.is_authenticated:
        return None
    profile = get_or_create_profile(request.user)
    return redirect(dashboard_name_for_role(profile.role))


def update_profile_from_request(profile, request):
    profile.phone = request.POST.get("phone", profile.phone)
    profile.bio = request.POST.get("bio", profile.bio)
    if request.FILES.get("photo"):
        profile.photo = request.FILES["photo"]
    profile.save()


def sync_realtor_for_profile(profile):
    if profile.role not in (UserProfile.ROLE_AGENT, UserProfile.ROLE_DEVELOPER):
        return None

    full_name = f"{profile.user.first_name} {profile.user.last_name}".strip()
    name = full_name or profile.user.username
    realtor, _ = Realtor.objects.get_or_create(
        email=profile.user.email,
        defaults={
            "name": name,
            "phone": profile.phone or "",
            "description": profile.bio,
            "photo": profile.photo,
        },
    )
    realtor.name = name
    realtor.phone = profile.phone or realtor.phone
    realtor.description = profile.bio
    if profile.photo:
        realtor.photo = profile.photo
    realtor.save()
    return realtor


class RedirectAuthenticatedMixin:
    def dispatch(self, request, *args, **kwargs):
        authenticated_redirect = redirect_if_authenticated(request)
        if authenticated_redirect:
            return authenticated_redirect
        return super().dispatch(request, *args, **kwargs)


class RegisterView(RedirectAuthenticatedMixin, View):
    template_name = "accounts/register.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        first_name = request.POST["first_name"]
        last_name = request.POST["last_name"]
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        password2 = request.POST["password2"]
        role = request.POST.get("role", UserProfile.ROLE_USER)
        phone = request.POST.get("phone", "")
        bio = request.POST.get("bio", "")
        photo = request.FILES.get("photo")

        if role not in ALLOWED_REGISTRATION_ROLES:
            messages.error(request, "Invalid account type selected")
            return redirect("register")

        if password != password2:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "That username is taken")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "That email is being used")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name,
        )
        profile = get_or_create_profile(user)
        profile.role = role
        profile.phone = phone
        profile.bio = bio
        if photo:
            profile.photo = photo
        profile.save()
        sync_realtor_for_profile(profile)

        auth.login(request, user)
        messages.success(request, "Registration successful. You are now logged in.")
        return redirect(dashboard_name_for_role(profile.role))


class LoginView(RedirectAuthenticatedMixin, View):
    template_name = "accounts/login.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        username = request.POST["username"]
        password = request.POST["password"]
        user = auth.authenticate(username=username, password=password)
        if user is None:
            messages.error(request, "Invalid credentials")
            return redirect("login")

        profile = get_or_create_profile(user)
        auth.login(request, user)
        messages.success(request, "You are now logged in")
        return redirect(dashboard_name_for_role(profile.role))


class LogoutView(View):
    def get(self, request):
        return redirect("index")

    def post(self, request):
        auth.logout(request)
        messages.success(request, "You are now logged out")
        return redirect("index")


class DashboardView(LoginRequiredMixin, View):
    login_url = "login"

    def get(self, request):
        profile = get_or_create_profile(request.user)
        if profile.role != UserProfile.ROLE_USER:
            return redirect(dashboard_name_for_role(profile.role))

        user_contacts = Contact.objects.order_by("-contact_date").filter(
            user_id=request.user.id
        )
        context = {"contacts": user_contacts, "profile": profile}
        return render(request, "accounts/dashboard.html", context)


class AgentDashboardView(LoginRequiredMixin, View):
    login_url = "login"

    def get(self, request):
        profile = get_or_create_profile(request.user)
        if profile.role != UserProfile.ROLE_AGENT:
            messages.error(request, "Only agents can access this dashboard")
            return redirect("dashboard")

        my_listings = Listing.objects.filter(owner_profile=profile).order_by("-list_date")
        listing_ids = my_listings.values_list("id", flat=True)
        inquiries = Contact.objects.filter(listing_id__in=listing_ids).order_by(
            "-contact_date"
        )
        context = {
            "profile": profile,
            "listings": my_listings,
            "inquiries": inquiries,
        }
        return render(request, "accounts/agent_dashboard.html", context)


class DeveloperDashboardView(LoginRequiredMixin, View):
    login_url = "login"

    def get(self, request):
        profile = get_or_create_profile(request.user)
        if profile.role != UserProfile.ROLE_DEVELOPER:
            messages.error(request, "Only developers can access this dashboard")
            return redirect("dashboard")

        my_listings = Listing.objects.filter(owner_profile=profile).order_by("-list_date")
        listing_count = my_listings.count()
        total_value = sum(item.price for item in my_listings)
        context = {
            "profile": profile,
            "listings": my_listings,
            "listing_count": listing_count,
            "total_value": total_value,
        }
        return render(request, "accounts/developer_dashboard.html", context)


class EditProfileView(LoginRequiredMixin, View):
    login_url = "login"

    def get(self, request):
        profile = get_or_create_profile(request.user)
        return render(request, "accounts/edit_profile.html", {"profile": profile})

    def post(self, request):
        profile = get_or_create_profile(request.user)
        request.user.first_name = request.POST.get("first_name", request.user.first_name)
        request.user.last_name = request.POST.get("last_name", request.user.last_name)
        request.user.email = request.POST.get("email", request.user.email)
        request.user.save()

        update_profile_from_request(profile, request)
        sync_realtor_for_profile(profile)
        messages.success(request, "Profile updated")
        return redirect(dashboard_name_for_role(profile.role))


class DeleteInquiryView(LoginRequiredMixin, View):
    login_url = "login"

    def handle(self, request, inquiry_id):
        inquiry = get_object_or_404(Contact, id=inquiry_id, user_id=request.user.id)
        inquiry.delete()
        messages.success(request, "Inquiry removed")
        return redirect("dashboard")

    def get(self, request, inquiry_id):
        return self.handle(request, inquiry_id)

    def post(self, request, inquiry_id):
        return self.handle(request, inquiry_id)


class UpgradeRoleView(LoginRequiredMixin, View):
    login_url = "login"
    template_name = "accounts/upgrade_role.html"

    def get(self, request):
        profile = get_or_create_profile(request.user)
        if profile.role != UserProfile.ROLE_USER:
            messages.error(request, "Only normal users can upgrade account type")
            return redirect(dashboard_name_for_role(profile.role))
        return render(request, self.template_name, {"profile": profile})

    def post(self, request):
        profile = get_or_create_profile(request.user)
        if profile.role != UserProfile.ROLE_USER:
            messages.error(request, "Only normal users can upgrade account type")
            return redirect(dashboard_name_for_role(profile.role))

        new_role = request.POST.get("role")
        if new_role not in {UserProfile.ROLE_AGENT, UserProfile.ROLE_DEVELOPER}:
            messages.error(request, "Select a valid role")
            return redirect("upgrade_role")

        # Upgrade shares the same profile sync path used by edit/register so
        # realtor data stays in sync whenever a user becomes agent/developer.
        profile.role = new_role
        update_profile_from_request(profile, request)
        sync_realtor_for_profile(profile)
        messages.success(request, "Account upgraded successfully")
        return redirect(dashboard_name_for_role(profile.role))
