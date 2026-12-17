from rest_framework import serializers
from .models import Campaign, Donation


class DonationSerializer(serializers.ModelSerializer):
    donor_name = serializers.ReadOnlyField(source='donor.username')

    class Meta:
        model = Donation
        fields = ['id', 'campaign', 'donor', 'donor_name', 'amount', 'message', 'created_at']
        read_only_fields = ['donor']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value


class CampaignSerializer(serializers.ModelSerializer):
    organiser_name = serializers.ReadOnlyField(source='organiser.username')
    remaining = serializers.ReadOnlyField()
    is_active = serializers.ReadOnlyField()
    donations_count = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = [
            'id', 'organiser', 'organiser_name', 'title', 'description',
            'goal_amount', 'raised_amount', 'remaining', 'is_active',
            'deadline', 'created_at', 'donations_count'
        ]
        read_only_fields = ['organiser', 'raised_amount']

    def get_donations_count(self, obj):
        return obj.donations.count()