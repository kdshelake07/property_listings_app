from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from listings.models import Listing
from .serializers import ListingSerializer, RegisterSerializer, UserSerializer, ContactInquirySerializer
from contacts.tasks import send_inquiry_email_task
from django.core.cache import cache
from .throttles import InquiryThrottle


class ListingsAPIView(ListAPIView):
    serializer_class = ListingSerializer
    
    def list(self, request, *args, **kwargs):
        cache_key = f"api:listings:{request.get_full_path()}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=180)
        return response

    def get_queryset(self):
        qs = Listing.objects.filter(is_published=True).select_related("realtor").order_by("-list_date")
        
        keywords = self.request.query_params.get("keywords")
        city = self.request.query_params.get("city")
        state = self.request.query_params.get("state")
        bedrooms_lte = self.request.query_params.get("bedrooms_lte")
        price_lte = self.request.query_params.get("price_lte")
        
        if keywords:
            qs = qs.filter(description__icontains=keywords)
        if city:
            qs = qs.filter(city__iexact=city)
        if state:
            qs = qs.filter(state__iexact=state)
        if bedrooms_lte:
            try:
               qs = qs.filter(bedrooms__lte=int(bedrooms_lte))
            except ValueError:
                pass
            
        if price_lte:
            try:
                qs = qs.filter(price__lte=int(price_lte))
            except ValueError:
                pass
        return qs
    
class ListingDetailAPIView(RetrieveAPIView):
    queryset = Listing.objects.filter(is_published=True).select_related("realtor")
    serializer_class = ListingSerializer
    lookup_field = "pk"
    
class RegisterAPIView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    
class UserDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class ContactInquiryAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [InquiryThrottle]

    def post(self, request):
        serializer = ContactInquirySerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        result = serializer.save()

        send_inquiry_email_task.delay(
            listing_title=result["listing_title"],
            realtor_email=result["realtor_email"],
        )

        return Response(
            {"message": "Inquiry submitted successfully."},
            status=status.HTTP_201_CREATED,
        )
