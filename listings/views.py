from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import UserProfile
from realtors.models import Realtor

from .forms import ListingForm, ListingReviewForm
from .models import Listing
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .choices import price_choices, bedroom_choices, state_choices
from .models import ListingReview

# Create your views here.
def listings(request):
    listings = Listing.objects.all().order_by('-list_date').filter(is_published=True)
    paginator = Paginator(listings, 6) 
    page = request.GET.get('page')
    paged_listings = paginator.get_page(page)
    context = {
        'listings': paged_listings
    }
    return render(request, 'listings/listings.html', context)
def search(request):
    query_list = Listing.objects.all().order_by('-list_date')
    # Keywords
    if 'keywords' in request.GET:
        keywords = request.GET['keywords']
        if keywords:
            query_list = query_list.filter(description__icontains=keywords)
            
    # City
    if 'city' in request.GET:
        city = request.GET['city']
        if city:
            query_list = query_list.filter(city__iexact=city)
    # State
    if 'state' in request.GET:
        state = request.GET['state']
        if state:
            query_list = query_list.filter(state__iexact=state)
    # Bedrooms
    if 'bedrooms' in request.GET:
        bedrooms = request.GET['bedrooms']
        if bedrooms:
            query_list = query_list.filter(bedrooms__lte=bedrooms)
    # Price
    if 'price' in request.GET:
        price = request.GET['price']
        if price:
            query_list = query_list.filter(price__lte=price)
    
    context = {
        'state_choices': state_choices,
        'bedroom_choices': bedroom_choices,
        'price_choices': price_choices,
        'listings': query_list,
        'values': request.GET
    }
    return render(request, 'listings/search.html', context)

def listing(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    reviews = listing.reviews.select_related("user")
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
        can_manage = _can_manage_listings(profile)
        is_owner = listing.owner_profile_id == profile.id
    
    context = {
        "listing": listing,
        "reviews": reviews,
        "review_count": review_count,
        "average_rating": round(average_rating, 1),
        "can_review": can_review,
        "can_manage": can_manage,
        "is_owner": is_owner,
    }
    return render(request, 'listings/listing.html', context)


def _get_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user, defaults={"role": UserProfile.ROLE_USER}
    )
    return profile


def _can_manage_listings(profile):
    return profile.role in {UserProfile.ROLE_AGENT, UserProfile.ROLE_DEVELOPER}


def _resolve_realtor(profile):
    name = f"{profile.user.first_name} {profile.user.last_name}".strip() or profile.user.username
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


@login_required(login_url="login")
def create_listing(request):
    profile = _get_profile(request.user)
    if not _can_manage_listings(profile):
        messages.error(request, "Only agents and developers can add listings")
        return redirect("dashboard")

    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner_profile = profile
            item.realtor = _resolve_realtor(profile)
            item.save()
            messages.success(request, "Listing created successfully")
            return redirect("listing", listing_id=item.id)
    else:
        form = ListingForm()

    return render(request, "listings/manage_listing.html", {"form": form, "mode": "Create"})


@login_required(login_url="login")
def edit_listing(request, listing_id):
    listing_obj = get_object_or_404(Listing, pk=listing_id)
    profile = _get_profile(request.user)
    is_owner = listing_obj.owner_profile_id == profile.id
    if not request.user.is_superuser and (not _can_manage_listings(profile) or not is_owner):
        messages.error(request, "You can only edit your own listings")
        return redirect("dashboard")

    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES, instance=listing_obj)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner_profile = profile
            item.realtor = _resolve_realtor(profile)
            item.save()
            messages.success(request, "Listing updated successfully")
            return redirect("listing", listing_id=item.id)
    else:
        form = ListingForm(instance=listing_obj)

    return render(request, "listings/manage_listing.html", {"form": form, "mode": "Edit", "listing_obj": listing_obj})


@login_required(login_url="login")
def delete_listing(request, listing_id):
    listing_obj = get_object_or_404(Listing, pk=listing_id)
    profile = _get_profile(request.user)
    is_owner = listing_obj.owner_profile_id == profile.id
    if not request.user.is_superuser and (not _can_manage_listings(profile) or not is_owner):
        messages.error(request, "You can only delete your own listings")
        return redirect("dashboard")
    if request.method == "POST":
        listing_obj.delete()
        messages.success(request, "Listing deleted successfully")
    return redirect("dashboard")


@login_required(login_url="login")
def add_review(request, listing_id):
    listing_obj = get_object_or_404(Listing, pk=listing_id)
    profile = _get_profile(request.user)
    if profile.role != UserProfile.ROLE_USER:
        messages.error(request, "Only normal users can submit ratings and reviews")
        return redirect("listing", listing_id=listing_obj.id)

    form = ListingReviewForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Provide a valid rating between 1 and 5")
        return redirect("listing", listing_id=listing_obj.id)

    review, _ = ListingReview.objects.get_or_create(
        listing=listing_obj, user=request.user, defaults=form.cleaned_data
    )
    review.rating = form.cleaned_data["rating"]
    review.comment = form.cleaned_data["comment"]
    review.save()
    messages.success(request, "Your review has been saved")
    return redirect("listing", listing_id=listing_obj.id)
