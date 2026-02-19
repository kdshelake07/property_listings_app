from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from accounts.models import UserProfile
from realtors.models import Realtor

from .choices import bedroom_choices, price_choices, state_choices
from .forms import ListingForm, ListingReviewForm
from .models import Listing, ListingReview


def get_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user, defaults={"role": UserProfile.ROLE_USER}
    )
    return profile


def can_manage_listings(profile):
    return profile.role in {UserProfile.ROLE_AGENT, UserProfile.ROLE_DEVELOPER}


def resolve_realtor(profile):
    name = (
        f"{profile.user.first_name} {profile.user.last_name}".strip()
        or profile.user.username
    )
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


class ListingsView(View):
    template_name = "listings/listings.html"

    def get(self, request):
        listings_qs = Listing.objects.filter(is_published=True).order_by("-list_date")
        paginator = Paginator(listings_qs, 6)
        page = request.GET.get("page")
        paged_listings = paginator.get_page(page)
        context = {"listings": paged_listings}
        return render(request, self.template_name, context)


class ListingSearchView(View):
    template_name = "listings/search.html"

    def get(self, request):
        query_list = Listing.objects.filter(is_published=True).order_by("-list_date")
        keywords = request.GET.get("keywords")
        city = request.GET.get("city")
        state = request.GET.get("state")
        bedrooms = request.GET.get("bedrooms")
        price = request.GET.get("price")

        if keywords:
            query_list = query_list.filter(description__icontains=keywords)
        if city:
            query_list = query_list.filter(city__iexact=city)
        if state:
            query_list = query_list.filter(state__iexact=state)
        if bedrooms:
            query_list = query_list.filter(bedrooms__lte=bedrooms)
        if price:
            query_list = query_list.filter(price__lte=price)

        context = {
            "state_choices": state_choices,
            "bedroom_choices": bedroom_choices,
            "price_choices": price_choices,
            "listings": query_list,
            "values": request.GET,
        }
        return render(request, self.template_name, context)


class ListingDetailView(View):
    template_name = "listings/listing.html"

    def get(self, request, listing_id):
        if not request.user.is_authenticated:
            messages.info(request, "Please register or log in to view property details")
            return redirect("register")

        listing_obj = get_object_or_404(Listing, pk=listing_id)
        reviews = listing_obj.reviews.select_related("user")
        review_count = reviews.count()
        average_rating = (
            sum(item.rating for item in reviews) / review_count if review_count else 0
        )
        can_review = False
        can_manage = False
        is_owner = False
        if request.user.is_authenticated:
            profile, _ = UserProfile.objects.get_or_create(
                user=request.user, defaults={"role": UserProfile.ROLE_USER}
            )
            can_review = profile.role == UserProfile.ROLE_USER
            can_manage = can_manage_listings(profile)
            is_owner = listing_obj.owner_profile_id == profile.id

        context = {
            "listing": listing_obj,
            "reviews": reviews,
            "review_count": review_count,
            "average_rating": round(average_rating, 1),
            "can_review": can_review,
            "can_manage": can_manage,
            "is_owner": is_owner,
        }
        return render(request, self.template_name, context)


class CreateListingView(LoginRequiredMixin, View):
    login_url = "login"
    template_name = "listings/manage_listing.html"

    def get(self, request):
        profile = get_profile(request.user)
        if not can_manage_listings(profile):
            messages.error(request, "Only agents and developers can add listings")
            return redirect("dashboard")

        form = ListingForm()
        return render(request, self.template_name, {"form": form, "mode": "Create"})

    def post(self, request):
        profile = get_profile(request.user)
        if not can_manage_listings(profile):
            messages.error(request, "Only agents and developers can add listings")
            return redirect("dashboard")

        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner_profile = profile
            item.realtor = resolve_realtor(profile)
            item.save()
            messages.success(request, "Listing created successfully")
            return redirect("listing", listing_id=item.id)

        return render(request, self.template_name, {"form": form, "mode": "Create"})


class EditListingView(LoginRequiredMixin, View):
    login_url = "login"
    template_name = "listings/manage_listing.html"

    def get_allowed_listing(self, request, listing_id):
        listing_obj = get_object_or_404(Listing, pk=listing_id)
        profile = get_profile(request.user)
        is_owner = listing_obj.owner_profile_id == profile.id
        if not request.user.is_superuser and (
            not can_manage_listings(profile) or not is_owner
        ):
            messages.error(request, "You can only edit your own listings")
            return None, profile, redirect("dashboard")
        return listing_obj, profile, None

    def get(self, request, listing_id):
        listing_obj, _, blocked = self.get_allowed_listing(request, listing_id)
        if blocked:
            return blocked

        form = ListingForm(instance=listing_obj)
        return render(
            request,
            self.template_name,
            {"form": form, "mode": "Edit", "listing_obj": listing_obj},
        )

    def post(self, request, listing_id):
        listing_obj, profile, blocked = self.get_allowed_listing(request, listing_id)
        if blocked:
            return blocked

        form = ListingForm(request.POST, request.FILES, instance=listing_obj)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner_profile = profile
            item.realtor = resolve_realtor(profile)
            item.save()
            messages.success(request, "Listing updated successfully")
            return redirect("listing", listing_id=item.id)

        return render(
            request,
            self.template_name,
            {"form": form, "mode": "Edit", "listing_obj": listing_obj},
        )


class DeleteListingView(LoginRequiredMixin, View):
    login_url = "login"

    def post(self, request, listing_id):
        listing_obj = get_object_or_404(Listing, pk=listing_id)
        profile = get_profile(request.user)
        is_owner = listing_obj.owner_profile_id == profile.id
        if not request.user.is_superuser and (
            not can_manage_listings(profile) or not is_owner
        ):
            messages.error(request, "You can only delete your own listings")
            return redirect("dashboard")

        listing_obj.delete()
        messages.success(request, "Listing deleted successfully")
        return redirect("dashboard")

    def get(self, request, listing_id):
        listing_obj = get_object_or_404(Listing, pk=listing_id)
        profile = get_profile(request.user)
        is_owner = listing_obj.owner_profile_id == profile.id
        if not request.user.is_superuser and (
            not can_manage_listings(profile) or not is_owner
        ):
            messages.error(request, "You can only delete your own listings")
            return redirect("dashboard")
        return redirect("dashboard")


class AddReviewView(LoginRequiredMixin, View):
    login_url = "login"

    def post(self, request, listing_id):
        listing_obj = get_object_or_404(Listing, pk=listing_id)
        profile = get_profile(request.user)
        if profile.role != UserProfile.ROLE_USER:
            messages.error(request, "Only normal users can submit ratings and reviews")
            return redirect("listing", listing_id=listing_obj.id)

        form = ListingReviewForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Provide a valid rating between 1 and 5")
            return redirect("listing", listing_id=listing_obj.id)

        # One review per (listing, user): get_or_create preserves existing row
        # and then we update fields to support review edits via the same form.
        review, _ = ListingReview.objects.get_or_create(
            listing=listing_obj, user=request.user, defaults=form.cleaned_data
        )
        review.rating = form.cleaned_data["rating"]
        review.comment = form.cleaned_data["comment"]
        review.save()
        messages.success(request, "Your review has been saved")
        return redirect("listing", listing_id=listing_obj.id)

    def get(self, request, listing_id):
        return redirect("listing", listing_id=listing_id)
