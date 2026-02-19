from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.views import View

from accounts.models import UserProfile
from listings.models import Listing

from .models import Contact


class ContactView(View):
    def post(self, request):
        if not request.user.is_authenticated:
            messages.error(request, "Please login as a normal user to make inquiries")
            return redirect("login")

        profile, _ = UserProfile.objects.get_or_create(
            user=request.user, defaults={"role": UserProfile.ROLE_USER}
        )
        if profile.role != UserProfile.ROLE_USER:
            messages.error(request, "Only normal users can submit inquiries")
            return redirect("listing", listing_id=request.POST["listing_id"])

        listing_id = request.POST["listing_id"]
        listing = request.POST["listing"]
        name = request.POST["name"]
        email = request.POST["email"]
        phone = request.POST["phone"]
        message = request.POST["message"]
        user_id = request.user.id
        realtor_email = request.POST["realtor_email"]
        recipient_user_id = None

        listing_obj = Listing.objects.filter(id=listing_id).first()
        if listing_obj and listing_obj.owner_profile_id:
            recipient_user_id = listing_obj.owner_profile.user_id

        has_contacted = Contact.objects.filter(listing_id=listing_id, user_id=user_id)
        if has_contacted:
            messages.error(request, "You have already made an inquiry for this listing")
            return redirect("/listings/listing/" + listing_id)

        contact = Contact(
            listing=listing,
            listing_id=listing_id,
            name=name,
            email=email,
            phone=phone,
            message=message,
            user_id=user_id,
            recipient_user_id=recipient_user_id,
        )
        contact.save()

        send_mail(
            "Property Listing Inquiry",
            "There has been an inquiry for "
            + listing
            + ". Sign into the admin panel for more info",
            "thekdshelake@gmail.com",
            [realtor_email, "kishshylke@gmail.com"],
            fail_silently=False,
        )
        messages.success(
            request,
            "Your request has been submitted, a realtor will get back to you soon.",
        )
        return redirect("/listings/listing/" + listing_id)
