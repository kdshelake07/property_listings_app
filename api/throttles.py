from rest_framework.throttling import UserRateThrottle


class InquiryThrottle(UserRateThrottle):
    scope = "inquiry"
