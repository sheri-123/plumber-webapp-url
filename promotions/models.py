from django.db import models
from django.conf import settings
from django.utils import timezone

class Promotion(models.Model):
    PROMOTION_TYPES = [
        ('hot_deal', 'Hot Deal'),
        ('new', 'New'),
        ('limited', 'Limited'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    image_url = models.URLField()
    original_price = models.DecimalField(max_digits=10, decimal_places=2)
    discounted_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percentage = models.IntegerField()
    promotion_type = models.CharField(max_length=20, choices=PROMOTION_TYPES)
    duration_hours = models.IntegerField(default=48)
    warranty_years = models.IntegerField(default=1)
    guarantee_days = models.IntegerField(default=90)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return self.title

class ClaimedOffer(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    promotion = models.ForeignKey(Promotion, on_delete=models.CASCADE)
    claimed_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    
    class Meta:
        app_label = 'promotions'
        unique_together = ['user', 'promotion']
    
    def __str__(self):
        return f"{self.user.username} - {self.promotion.title}"

class SeasonalOffer(models.Model):
    SEASONS = [
        ('spring', 'Spring'),
        ('summer', 'Summer'),
        ('fall', 'Fall'),
        ('winter', 'Winter'),
        ('holiday', 'Holiday'),
    ]
    
    season = models.CharField(max_length=20, choices=SEASONS)
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=10)
    discount = models.IntegerField(default=0)
    services_included = models.TextField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return f"{self.season} - {self.name}"

class ReferralProgram(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    referral_code = models.CharField(max_length=20, unique=True)
    total_referrals = models.IntegerField(default=0)
    total_earned = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return f"{self.user.username} - {self.referral_code}"

class Referral(models.Model):
    referrer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='referrals_made')
    referred_email = models.EmailField()
    referred_name = models.CharField(max_length=100, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return f"{self.referrer.username} -> {self.referred_email}"

class LoyaltyLevel(models.Model):
    LEVELS = [
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
    ]
    
    level = models.CharField(max_length=20, choices=LEVELS)
    name = models.CharField(max_length=100)
    services_required = models.IntegerField()
    discount_percentage = models.IntegerField()
    benefits = models.JSONField(default=list)
    color = models.CharField(max_length=20, default='#CD7F32')
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return self.name

class UserLoyalty(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    loyalty_level = models.ForeignKey(LoyaltyLevel, on_delete=models.CASCADE)
    services_completed = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return f"{self.user.username} - {self.loyalty_level.name}"

class EmailCampaign(models.Model):
    name = models.CharField(max_length=200)
    campaign_type = models.CharField(max_length=50)
    subscribers = models.IntegerField(default=0)
    open_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    conversion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return self.name

class SocialMediaPlatform(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10)
    followers = models.IntegerField(default=0)
    engagement_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return self.name

class PromotionPerformance(models.Model):
    promotion = models.ForeignKey(Promotion, on_delete=models.CASCADE)
    date = models.DateField()
    conversions = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    new_customers = models.IntegerField(default=0)
    satisfaction_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        app_label = 'promotions'
    
    def __str__(self):
        return f"{self.promotion.title} - {self.date}"