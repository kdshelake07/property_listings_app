from django.shortcuts import render
from django.views import View

from listings.choices import bedroom_choices, price_choices, state_choices
from listings.models import Listing
from realtors.models import Realtor


class IndexView(View):
    template_name = "pages/index.html"

    def get(self, request):
        listings = Listing.objects.order_by("-list_date").filter(is_published=True)[:3]
        context = {
            "listings": listings,
            "price_choices": price_choices,
            "bedroom_choices": bedroom_choices,
            "state_choices": state_choices,
        }
        return render(request, self.template_name, context)


class AboutView(View):
    template_name = "pages/about.html"

    def get(self, request):
        realtors = Realtor.objects.order_by("-hire_date")
        mvp_realtors = Realtor.objects.all().filter(is_mvp=True)
        context = {
            "realtors": realtors,
            "mvp_realtors": mvp_realtors,
        }
        return render(request, self.template_name, context)
