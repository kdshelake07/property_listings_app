import os
from io import BytesIO

import pytest
from django.contrib import messages
from django.contrib.auth.models import AnonymousUser, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory
from django.urls import reverse

from contacts.models import Contact
from listings.models import Listing
from realtors.models import Realtor

from .models import UserProfile
from .views import (
    dashboard_name_for_role,
    get_or_create_profile,
    redirect_if_authenticated,
    sync_realtor_for_profile,
    update_profile_from_request,
)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "property_listing_backend.settings")


@pytest.fixture(autouse=True)
def media_root(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def rf():
    return RequestFactory()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="jane",
        password="secret123",
        email="jane@example.com",
        first_name="Jane",
        last_name="Doe",
    )


@pytest.fixture
def agent_user(db):
    user = User.objects.create_user(
        username="agent1",
        password="secret123",
        email="agent1@example.com",
        first_name="Ari",
        last_name="Agent",
    )
    profile = get_or_create_profile(user)
    profile.role = UserProfile.ROLE_AGENT
    profile.phone = "111-222"
    profile.bio = "Agent bio"
    profile.save()
    return user


@pytest.fixture
def developer_user(db):
    user = User.objects.create_user(
        username="dev1",
        password="secret123",
        email="dev1@example.com",
        first_name="Dev",
        last_name="Eloper",
    )
    profile = get_or_create_profile(user)
    profile.role = UserProfile.ROLE_DEVELOPER
    profile.phone = "999-000"
    profile.bio = "Developer bio"
    profile.save()
    return user


@pytest.fixture
def test_image():
    from PIL import Image

    img = Image.new("RGB", (10, 10), color="red")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return SimpleUploadedFile("avatar.png", buffer.getvalue(), content_type="image/png")


@pytest.fixture
def realtor(db):
    return Realtor.objects.create(
        name="Realtor One",
        phone="555-123",
        email="realtor@example.com",
        description="Initial",
    )


@pytest.fixture
def listing(db, realtor, test_image):
    return Listing.objects.create(
        realtor=realtor,
        owner_profile=None,
        title="Listing One",
        address="123 Main",
        city="City",
        state="State",
        zipcode="12345",
        map_url="https://example.com",
        description="Great home",
        price=250000,
        bedrooms=3,
        bathrooms=2.0,
        garage=1,
        sqft=1400,
        lot_size=1.2,
        photo_main=test_image,
    )


@pytest.mark.django_db
def test_get_or_create_profile_creates_default_role(user):
    profile = get_or_create_profile(user)
    assert profile.role == UserProfile.ROLE_USER
    assert profile.user == user


@pytest.mark.django_db
def test_get_or_create_profile_returns_existing(user):
    profile = get_or_create_profile(user)
    profile.role = UserProfile.ROLE_AGENT
    profile.save()
    fetched = get_or_create_profile(user)
    assert fetched.id == profile.id
    assert fetched.role == UserProfile.ROLE_AGENT


def test_dashboard_name_for_role():
    assert dashboard_name_for_role(UserProfile.ROLE_USER) == "dashboard"
    assert dashboard_name_for_role(UserProfile.ROLE_AGENT) == "agent_dashboard"
    assert dashboard_name_for_role(UserProfile.ROLE_DEVELOPER) == "developer_dashboard"


@pytest.mark.django_db
def test_redirect_if_authenticated_none_for_anonymous(rf):
    request = rf.get("/")
    request.user = AnonymousUser()
    assert redirect_if_authenticated(request) is None


@pytest.mark.django_db
def test_redirect_if_authenticated_redirects_to_role_dashboard(rf, agent_user):
    request = rf.get("/")
    request.user = agent_user
    response = redirect_if_authenticated(request)
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")


@pytest.mark.django_db
def test_update_profile_from_request_updates_fields(rf, user, test_image):
    profile = get_or_create_profile(user)
    request = rf.post(
        "/",
        data={"phone": "555-000", "bio": "New bio", "photo": test_image},
    )
    update_profile_from_request(profile, request)
    profile.refresh_from_db()
    assert profile.phone == "555-000"
    assert profile.bio == "New bio"
    assert profile.photo.name.endswith("avatar.png")


@pytest.mark.django_db
def test_sync_realtor_for_profile_returns_none_for_user_role(user):
    profile = get_or_create_profile(user)
    assert sync_realtor_for_profile(profile) is None
    assert Realtor.objects.count() == 0


@pytest.mark.django_db
def test_sync_realtor_for_profile_creates_realtor_for_agent(agent_user):
    profile = get_or_create_profile(agent_user)
    profile.role = UserProfile.ROLE_AGENT
    profile.phone = "123"
    profile.bio = "Agent profile"
    profile.save()
    realtor = sync_realtor_for_profile(profile)
    assert realtor is not None
    assert realtor.email == agent_user.email
    assert realtor.name == f"{agent_user.first_name} {agent_user.last_name}"
    assert realtor.phone == "123"
    assert realtor.description == "Agent profile"


@pytest.mark.django_db
def test_sync_realtor_for_profile_updates_existing(developer_user, test_image):
    profile = get_or_create_profile(developer_user)
    profile.role = UserProfile.ROLE_DEVELOPER
    profile.phone = "777"
    profile.bio = "Updated bio"
    profile.photo = test_image
    profile.save()
    existing = Realtor.objects.create(
        name="Old Name",
        phone="000",
        email=developer_user.email,
        description="Old",
    )
    realtor = sync_realtor_for_profile(profile)
    existing.refresh_from_db()
    assert realtor.id == existing.id
    assert existing.name == f"{developer_user.first_name} {developer_user.last_name}"
    assert existing.phone == "777"
    assert existing.description == "Updated bio"
    assert existing.photo.name.endswith("avatar.png")


@pytest.mark.django_db
def test_register_get_renders(client):
    response = client.get(reverse("register"))
    assert response.status_code == 200
    assert "accounts/register.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_register_redirects_authenticated_user(client, user):
    client.force_login(user)
    response = client.get(reverse("register"))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")


@pytest.mark.django_db
def test_register_rejects_invalid_role(client):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "A",
            "last_name": "B",
            "username": "newuser",
            "email": "new@example.com",
            "password": "pass12345",
            "password2": "pass12345",
            "role": "invalid",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("register")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Invalid account type selected" in msgs


@pytest.mark.django_db
def test_register_rejects_password_mismatch(client):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "A",
            "last_name": "B",
            "username": "newuser",
            "email": "new@example.com",
            "password": "pass12345",
            "password2": "pass12346",
            "role": UserProfile.ROLE_USER,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("register")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Passwords do not match" in msgs


@pytest.mark.django_db
def test_register_rejects_duplicate_username(client, user):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "A",
            "last_name": "B",
            "username": user.username,
            "email": "new@example.com",
            "password": "pass12345",
            "password2": "pass12345",
            "role": UserProfile.ROLE_USER,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("register")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "That username is taken" in msgs


@pytest.mark.django_db
def test_register_rejects_duplicate_email(client, user):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "A",
            "last_name": "B",
            "username": "newuser",
            "email": user.email,
            "password": "pass12345",
            "password2": "pass12345",
            "role": UserProfile.ROLE_USER,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("register")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "That email is being used" in msgs


@pytest.mark.django_db
def test_register_success_creates_user_profile_and_logs_in(client):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "Reg",
            "last_name": "User",
            "username": "reguser",
            "email": "reg@example.com",
            "password": "pass12345",
            "password2": "pass12345",
            "role": UserProfile.ROLE_USER,
            "phone": "111-222",
            "bio": "Bio text",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("dashboard")
    user = User.objects.get(username="reguser")
    profile = user.profile
    assert profile.role == UserProfile.ROLE_USER
    assert profile.phone == "111-222"
    assert profile.bio == "Bio text"
    assert "_auth_user_id" in client.session
    assert Realtor.objects.filter(email=user.email).count() == 0


@pytest.mark.django_db
def test_register_agent_creates_realtor(client):
    response = client.post(
        reverse("register"),
        data={
            "first_name": "Agent",
            "last_name": "User",
            "username": "agentx",
            "email": "agentx@example.com",
            "password": "pass12345",
            "password2": "pass12345",
            "role": UserProfile.ROLE_AGENT,
            "phone": "101-202",
            "bio": "Agent bio",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")
    realtor = Realtor.objects.get(email="agentx@example.com")
    assert realtor.name == "Agent User"
    assert realtor.phone == "101-202"
    assert realtor.description == "Agent bio"


@pytest.mark.django_db
def test_login_get_renders(client):
    response = client.get(reverse("login"))
    assert response.status_code == 200
    assert "accounts/login.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_login_invalid_credentials(client):
    response = client.post(
        reverse("login"),
        data={"username": "nouser", "password": "bad"},
    )
    assert response.status_code == 302
    assert response.url == reverse("login")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Invalid credentials" in msgs


@pytest.mark.django_db
def test_login_success_redirects_by_role(client, agent_user):
    response = client.post(
        reverse("login"),
        data={"username": "agent1", "password": "secret123"},
    )
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")
    assert "_auth_user_id" in client.session


@pytest.mark.django_db
def test_login_redirects_authenticated_user(client, user):
    client.force_login(user)
    response = client.get(reverse("login"))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")


@pytest.mark.django_db
def test_logout_get_redirects(client):
    response = client.get(reverse("logout"))
    assert response.status_code == 302
    assert response.url == reverse("index")


@pytest.mark.django_db
def test_logout_post_logs_out(client, user):
    client.force_login(user)
    response = client.post(reverse("logout"))
    assert response.status_code == 302
    assert response.url == reverse("index")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "You are now logged out" in msgs
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_dashboard_requires_login(client):
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


@pytest.mark.django_db
def test_dashboard_redirects_non_user_role(client, agent_user):
    client.force_login(agent_user)
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")


@pytest.mark.django_db
def test_dashboard_renders_contacts_for_user(client, user):
    client.force_login(user)
    Contact.objects.create(
        listing="Listing One",
        listing_id=1,
        name="Contact 1",
        email="c1@example.com",
        phone="123",
        message="hi",
        user_id=user.id,
    )
    Contact.objects.create(
        listing="Listing Two",
        listing_id=2,
        name="Contact 2",
        email="c2@example.com",
        phone="999",
        message="no",
        user_id=None,
    )
    response = client.get(reverse("dashboard"))
    assert response.status_code == 200
    assert "accounts/dashboard.html" in [t.name for t in response.templates]
    contacts = response.context["contacts"]
    assert contacts.count() == 1
    assert contacts.first().name == "Contact 1"


@pytest.mark.django_db
def test_agent_dashboard_rejects_non_agent(client, user):
    client.force_login(user)
    response = client.get(reverse("agent_dashboard"))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Only agents can access this dashboard" in msgs


@pytest.mark.django_db
def test_agent_dashboard_shows_listings_and_inquiries(client, agent_user, realtor, test_image):
    client.force_login(agent_user)
    profile = agent_user.profile
    listing1 = Listing.objects.create(
        realtor=realtor,
        owner_profile=profile,
        title="Listing A",
        address="1 A",
        city="City",
        state="State",
        zipcode="11111",
        map_url="https://example.com/a",
        description="A",
        price=100000,
        bedrooms=2,
        bathrooms=1.0,
        garage=1,
        sqft=900,
        lot_size=1.0,
        photo_main=test_image,
    )
    Listing.objects.create(
        realtor=realtor,
        owner_profile=None,
        title="Listing B",
        address="2 B",
        city="City",
        state="State",
        zipcode="22222",
        map_url="https://example.com/b",
        description="B",
        price=200000,
        bedrooms=3,
        bathrooms=2.0,
        garage=2,
        sqft=1200,
        lot_size=1.5,
        photo_main=test_image,
    )
    Contact.objects.create(
        listing="Listing A",
        listing_id=listing1.id,
        name="Inquiry",
        email="inq@example.com",
        phone="555",
        message="Hi",
        user_id=agent_user.id,
    )
    response = client.get(reverse("agent_dashboard"))
    assert response.status_code == 200
    assert "accounts/agent_dashboard.html" in [t.name for t in response.templates]
    listings = response.context["listings"]
    inquiries = response.context["inquiries"]
    assert listings.count() == 1
    assert listings.first().title == "Listing A"
    assert inquiries.count() == 1
    assert inquiries.first().listing_id == listing1.id


@pytest.mark.django_db
def test_developer_dashboard_rejects_non_developer(client, user):
    client.force_login(user)
    response = client.get(reverse("developer_dashboard"))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Only developers can access this dashboard" in msgs


@pytest.mark.django_db
def test_developer_dashboard_shows_totals(client, developer_user, realtor, test_image):
    client.force_login(developer_user)
    profile = developer_user.profile
    Listing.objects.create(
        realtor=realtor,
        owner_profile=profile,
        title="Dev Listing 1",
        address="1 Dev",
        city="City",
        state="State",
        zipcode="33333",
        map_url="https://example.com/1",
        description="D1",
        price=300000,
        bedrooms=2,
        bathrooms=1.0,
        garage=1,
        sqft=900,
        lot_size=1.0,
        photo_main=test_image,
    )
    Listing.objects.create(
        realtor=realtor,
        owner_profile=profile,
        title="Dev Listing 2",
        address="2 Dev",
        city="City",
        state="State",
        zipcode="44444",
        map_url="https://example.com/2",
        description="D2",
        price=400000,
        bedrooms=4,
        bathrooms=3.0,
        garage=2,
        sqft=2000,
        lot_size=2.0,
        photo_main=test_image,
    )
    response = client.get(reverse("developer_dashboard"))
    assert response.status_code == 200
    assert "accounts/developer_dashboard.html" in [t.name for t in response.templates]
    assert response.context["listing_count"] == 2
    assert response.context["total_value"] == 700000


@pytest.mark.django_db
def test_edit_profile_get_renders(client, user):
    client.force_login(user)
    response = client.get(reverse("edit_profile"))
    assert response.status_code == 200
    assert "accounts/edit_profile.html" in [t.name for t in response.templates]
    assert response.context["profile"].user == user


@pytest.mark.django_db
def test_edit_profile_post_updates_profile_and_user(client, agent_user, test_image):
    client.force_login(agent_user)
    response = client.post(
        reverse("edit_profile"),
        data={
            "first_name": "New",
            "last_name": "Name",
            "email": "new@example.com",
            "phone": "321",
            "bio": "Updated bio",
            "photo": test_image,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")
    agent_user.refresh_from_db()
    profile = agent_user.profile
    assert agent_user.first_name == "New"
    assert agent_user.last_name == "Name"
    assert agent_user.email == "new@example.com"
    assert profile.phone == "321"
    assert profile.bio == "Updated bio"
    assert profile.photo.name.endswith("avatar.png")
    realtor = Realtor.objects.get(email=agent_user.email)
    assert realtor.phone == "321"
    assert realtor.description == "Updated bio"


@pytest.mark.django_db
def test_delete_inquiry_removes_owned_inquiry(client, user):
    client.force_login(user)
    inquiry = Contact.objects.create(
        listing="Listing",
        listing_id=1,
        name="Contact",
        email="c@example.com",
        phone="123",
        message="hi",
        user_id=user.id,
    )
    response = client.post(reverse("delete_inquiry", args=[inquiry.id]))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")
    assert Contact.objects.filter(id=inquiry.id).count() == 0
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Inquiry removed" in msgs


@pytest.mark.django_db
def test_delete_inquiry_returns_404_for_other_user(client, user):
    other = User.objects.create_user(
        username="other",
        password="secret123",
        email="other@example.com",
    )
    inquiry = Contact.objects.create(
        listing="Listing",
        listing_id=1,
        name="Contact",
        email="c@example.com",
        phone="123",
        message="hi",
        user_id=other.id,
    )
    client.force_login(user)
    response = client.get(reverse("delete_inquiry", args=[inquiry.id]))
    assert response.status_code == 404


@pytest.mark.django_db
def test_upgrade_role_get_renders_for_user(client, user):
    client.force_login(user)
    response = client.get(reverse("upgrade_role"))
    assert response.status_code == 200
    assert "accounts/upgrade_role.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_upgrade_role_get_rejects_non_user_role(client, agent_user):
    client.force_login(agent_user)
    response = client.get(reverse("upgrade_role"))
    assert response.status_code == 302
    assert response.url == reverse("agent_dashboard")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Only normal users can upgrade account type" in msgs


@pytest.mark.django_db
def test_upgrade_role_post_rejects_non_user_role(client, developer_user):
    client.force_login(developer_user)
    response = client.post(reverse("upgrade_role"), data={"role": UserProfile.ROLE_AGENT})
    assert response.status_code == 302
    assert response.url == reverse("developer_dashboard")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Only normal users can upgrade account type" in msgs


@pytest.mark.django_db
def test_upgrade_role_post_rejects_invalid_role(client, user):
    client.force_login(user)
    response = client.post(reverse("upgrade_role"), data={"role": "invalid"})
    assert response.status_code == 302
    assert response.url == reverse("upgrade_role")
    msgs = [m.message for m in messages.get_messages(response.wsgi_request)]
    assert "Select a valid role" in msgs


@pytest.mark.django_db
def test_upgrade_role_post_updates_profile_and_syncs_realtor(client, user, test_image):
    client.force_login(user)
    response = client.post(
        reverse("upgrade_role"),
        data={
            "role": UserProfile.ROLE_DEVELOPER,
            "phone": "555-999",
            "bio": "Upgraded",
            "photo": test_image,
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("developer_dashboard")
    profile = user.profile
    profile.refresh_from_db()
    assert profile.role == UserProfile.ROLE_DEVELOPER
    assert profile.phone == "555-999"
    assert profile.bio == "Upgraded"
    realtor = Realtor.objects.get(email=user.email)
    assert realtor.description == "Upgraded"
    assert realtor.photo.name.endswith("avatar.png")
