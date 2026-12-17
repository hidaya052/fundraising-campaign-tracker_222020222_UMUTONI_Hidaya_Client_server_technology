from django.contrib.auth.models import User
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.db import transaction
from .models import Campaign, Donation
from .serializers import CampaignSerializer, DonationSerializer


class IsOrganiserOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.organiser == request.user


class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.all().order_by('-created_at')
    serializer_class = CampaignSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOrganiserOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(organiser=self.request.user)

    @action(detail=True, methods=['get'])
    def donations(self, request, pk=None):
        campaign = self.get_object()
        donations = campaign.donations.all().order_by('-created_at')
        return Response(DonationSerializer(donations, many=True).data)


class DonationViewSet(viewsets.ModelViewSet):
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Donation.objects.filter(donor=self.request.user).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        campaign_id = serializer.validated_data['campaign'].id
        amount = serializer.validated_data['amount']

        with transaction.atomic():
            campaign = Campaign.objects.select_for_update().get(id=campaign_id)

            if not campaign.is_active:
                return Response({"detail": "Campaign has ended."},
                                status=status.HTTP_400_BAD_REQUEST)
            if campaign.organiser == request.user:
                return Response({"detail": "Organiser cannot donate to own campaign."},
                                status=status.HTTP_400_BAD_REQUEST)
            if amount > campaign.remaining:
                return Response(
                    {"detail": f"Maximum allowed is {campaign.remaining} RWF."},
                    status=status.HTTP_400_BAD_REQUEST)

            donation = serializer.save(donor=request.user)
            campaign.raised_amount += amount
            campaign.save(update_fields=['raised_amount'])

        return Response(DonationSerializer(donation).data,
                        status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({'detail': 'username and password required'}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({'detail': 'username already taken'}, status=400)
    User.objects.create_user(username=username, password=password)
    return Response({'detail': 'user created'}, status=201)