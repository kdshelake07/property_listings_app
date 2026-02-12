from rest_framework import serializers
from listings.models import Listing
from contacts.models import Contact
from django.contrib.auth.models import User

class ListingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        fields = '__all__'
        

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'password', 'password2')

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError("Passwords do not match.")
        if User.objects.filter(username=attrs["username"]).exists():
            raise serializers.ValidationError("Username already exists.")
        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError("Email already exists.")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop("password2")
        return User.objects.create_user(**validated_data)
    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')
        
        
class ContactInquirySerializer(serializers.Serializer):
    listing_id = serializers.IntegerField()
    name = serializers.CharField(max_length=200)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    message = serializers.CharField(allow_blank=True, required=False)

    def validate_listing_id(self, value):
        if not Listing.objects.filter(pk=value, is_published=True).exists():
            raise serializers.ValidationError("Invalid listing_id")
        return value

    def create(self, validated_data):
        listing_obj = Listing.objects.select_related("realtor").get(pk=validated_data["listing_id"])
        user = self.context["request"].user

        if user.is_authenticated:
            already = Contact.objects.filter(
                listing_id=listing_obj.id,
                user_id=user.id,
            ).exists()
            if already:
                raise serializers.ValidationError("You already made an inquiry for this listing.")
            user_id = user.id
        else:
            user_id = None

        contact = Contact.objects.create(
            listing=listing_obj.title,
            listing_id=listing_obj.id,
            name=validated_data["name"],
            email=validated_data["email"],
            phone=validated_data["phone"],
            message=validated_data.get("message", ""),
            user_id=user_id,
        )

        return {
            "contact": contact,
            "listing_title": listing_obj.title,
            "realtor_email": listing_obj.realtor.email,
        }