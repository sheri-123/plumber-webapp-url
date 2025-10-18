from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from django.utils import timezone

# Sample data for promotions
def get_sample_promotions():
    return [
        {
            'id': '1',
            'title': 'Water Heater Installation',
            'description': 'Get a premium water heater installed with 15% discount and 2 years extra warranty.',
            'image_url': 'https://images.unsplash.com/photo-1621905252507-b35492cc74b4?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=600&q=80',
            'original_price': 1499.00,
            'discounted_price': 1274.00,
            'discount_percentage': 15,
            'promotion_type': 'hot_deal',
            'duration_hours': 48,
            'warranty_years': 5,
            'is_active': True
        },
        {
            'id': '2',
            'title': 'Premium Drain Cleaning',
            'description': 'Advanced drain cleaning with camera inspection. Unclog any drain with our special offer.',
            'image_url': 'https://images.unsplash.com/photo-1584622650111-993a426fbf0a?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=600&q=80',
            'original_price': 349.00,
            'discounted_price': 262.00,
            'discount_percentage': 25,
            'promotion_type': 'new',
            'duration_hours': 2,
            'guarantee_days': 90,
            'is_active': True
        },
        {
            'id': '3',
            'title': 'Annual Maintenance Package',
            'description': 'Complete plumbing system maintenance package with 4 visits per year and priority service.',
            'image_url': 'https://images.unsplash.com/photo-1600585154340-be6161a56a0c?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=600&q=80',
            'original_price': 999.00,
            'discounted_price': 699.00,
            'discount_percentage': 30,
            'promotion_type': 'limited',
            'duration_hours': 24,
            'warranty_years': 1,
            'is_active': True
        }
    ]

def get_sample_seasonal_offers():
    return [
        {
            'id': '1',
            'season': 'spring',
            'name': 'Spring Maintenance',
            'description': 'Complete system check after winter, including pipe inspection and outdoor faucet service.',
            'icon': '🌷',
            'discount': 15,
            'services_included': 'Pipe inspection, Outdoor faucet service, Water pressure check',
            'is_active': True
        },
        {
            'id': '2',
            'season': 'summer',
            'name': 'Summer Cooling',
            'description': 'Water heater maintenance and outdoor plumbing setup for summer activities.',
            'icon': '☀️',
            'discount': 20,
            'services_included': 'Water heater maintenance, Outdoor plumbing, Sprinkler system check',
            'is_active': True
        },
        {
            'id': '3',
            'season': 'fall',
            'name': 'Fall Preparation',
            'description': 'Pipe insulation and winterization services to prepare your plumbing for cold weather.',
            'icon': '🍂',
            'discount': 10,
            'services_included': 'Pipe insulation, Winterization, Heater check',
            'is_active': True
        },
        {
            'id': '4',
            'season': 'winter',
            'name': 'Winter Emergency',
            'description': 'Frozen pipe prevention and emergency services for harsh winter conditions.',
            'icon': '❄️',
            'discount': 0,
            'services_included': 'Emergency services, Frozen pipe prevention, 24/7 support',
            'is_active': True
        }
    ]

def get_sample_loyalty_levels():
    return [
        {
            'id': '1',
            'level': 'bronze',
            'name': 'Bronze Level',
            'services_required': 1,
            'discount_percentage': 5,
            'benefits': [
                '1-2 completed services',
                '5% discount on next service',
                'Priority scheduling',
                'Basic support'
            ],
            'color': '#CD7F32'
        },
        {
            'id': '2',
            'level': 'silver',
            'name': 'Silver Level',
            'services_required': 3,
            'discount_percentage': 10,
            'benefits': [
                '3-5 completed services',
                '10% discount on all services',
                'Free annual inspection',
                'Emergency service priority',
                'Extended warranty'
            ],
            'color': '#C0C0C0'
        },
        {
            'id': '3',
            'level': 'gold',
            'name': 'Gold Level',
            'services_required': 6,
            'discount_percentage': 15,
            'benefits': [
                '6+ completed services',
                '15% discount on all services',
                'Free bi-annual inspection',
                '24/7 dedicated support line',
                'No service call fees',
                'Free parts replacement'
            ],
            'color': '#FFD700'
        }
    ]

def get_sample_email_campaigns():
    return [
        {
            'id': '1',
            'name': 'Monthly Newsletter',
            'campaign_type': 'newsletter',
            'subscribers': 1248,
            'open_rate': 42.0,
            'conversion_rate': 8.5,
            'is_active': True
        },
        {
            'id': '2',
            'name': 'Special Offers',
            'campaign_type': 'promotional',
            'subscribers': 874,
            'open_rate': 38.0,
            'conversion_rate': 18.0,
            'is_active': True
        },
        {
            'id': '3',
            'name': 'Service Reminders',
            'campaign_type': 'reminder',
            'subscribers': 956,
            'open_rate': 92.0,
            'conversion_rate': 35.0,
            'is_active': True
        }
    ]

def get_sample_social_platforms():
    return [
        {
            'id': '1',
            'name': 'Facebook',
            'icon': '📘',
            'followers': 2458,
            'engagement_rate': 4.2
        },
        {
            'id': '2',
            'name': 'Instagram',
            'icon': '📸',
            'followers': 1893,
            'engagement_rate': 6.8
        },
        {
            'id': '3',
            'name': 'Twitter',
            'icon': '🐦',
            'followers': 1225,
            'engagement_rate': 3.5
        },
        {
            'id': '4',
            'name': 'LinkedIn',
            'icon': '💼',
            'followers': 867,
            'engagement_rate': 2.1
        },
        {
            'id': '5',
            'name': 'TikTok',
            'icon': '🎵',
            'followers': 1542,
            'engagement_rate': 8.9
        }
    ]

def promotions(request):
    # Get sample data
    promotions = get_sample_promotions()
    seasonal_offers = get_sample_seasonal_offers()
    loyalty_levels = get_sample_loyalty_levels()
    email_campaigns = get_sample_email_campaigns()
    social_platforms = get_sample_social_platforms()
    
    # Get referral data for current user
    referral_data = None
    if request.user.is_authenticated:
        referral_code = f'PLUMB{request.user.id:04d}'
        referral_data = {
            'referral_code': referral_code,
            'total_referrals': 127,
            'total_earned': 6350
        }
    else:
        referral_data = {
            'referral_code': 'PLUMB25',
            'total_referrals': 127,
            'total_earned': 6350
        }
    
    # User loyalty data
    user_loyalty = None
    if request.user.is_authenticated:
        user_loyalty = {
            'loyalty_level': 'bronze',
            'services_completed': 1,
            'points': 100
        }
    
    # Performance metrics
    performance_data = {
        'conversion_rate': 18.0,
        'revenue': 8420.00,
        'new_customers': 142,
        'satisfaction_rate': 4.8
    }
    
    context = {
        'promotions': promotions,
        'seasonal_offers': seasonal_offers,
        'referral_data': referral_data,
        'loyalty_levels': loyalty_levels,
        'user_loyalty': user_loyalty,
        'email_campaigns': email_campaigns,
        'social_platforms': social_platforms,
        'performance_data': performance_data,
    }
    
    return render(request, 'promotions/promotions.html', context)

@login_required
@require_POST
@csrf_exempt
def claim_offer(request):
    try:
        data = json.loads(request.body)
        promotion_id = data.get('promotion_id')
        
        # Simulate claiming offer
        promotions = get_sample_promotions()
        promotion = next((p for p in promotions if p['id'] == promotion_id), None)
        
        if promotion:
            return JsonResponse({
                'success': True,
                'message': f'Successfully claimed {promotion["title"]}!'
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'Promotion not found.'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error claiming offer. Please try again.'
        })

@login_required
@require_POST
@csrf_exempt
def book_offer(request):
    try:
        data = json.loads(request.body)
        promotion_id = data.get('promotion_id')
        
        # Simulate booking offer
        promotions = get_sample_promotions()
        promotion = next((p for p in promotions if p['id'] == promotion_id), None)
        
        if promotion:
            return JsonResponse({
                'success': True,
                'message': f'Successfully booked {promotion["title"]}! Our team will contact you shortly.'
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'Promotion not found.'
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error booking offer. Please try again.'
        })

@login_required
def get_seasonal_offers(request, season):
    try:
        seasonal_offers = get_sample_seasonal_offers()
        offers = [offer for offer in seasonal_offers if offer['season'] == season]
        
        offers_data = []
        for offer in offers:
            offers_data.append({
                'id': offer['id'],
                'name': offer['name'],
                'description': offer['description'],
                'icon': offer.get('icon', '🔧'),
                'discount': offer.get('discount', 0),
                'services_included': offer.get('services_included', ''),
            })
        
        return JsonResponse({
            'success': True,
            'offers': offers_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error loading seasonal offers.'
        })

@login_required
def get_referral_data(request):
    try:
        if request.user.is_authenticated:
            referral_code = f'PLUMB{request.user.id:04d}'
            return JsonResponse({
                'success': True,
                'referral_code': referral_code,
                'total_referrals': 127,
                'total_earned': 6350.00
            })
        else:
            return JsonResponse({
                'success': True,
                'referral_code': 'PLUMB25',
                'total_referrals': 127,
                'total_earned': 6350.00
            })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error loading referral data.'
        })

@login_required
def get_loyalty_data(request):
    try:
        loyalty_levels = get_sample_loyalty_levels()
        
        # Simulate user loyalty data
        user_loyalty = {
            'services_completed': 1,
            'points': 100,
            'current_level': 'bronze'
        }
        
        current_level = next((level for level in loyalty_levels if level['level'] == user_loyalty['current_level']), None)
        next_level = next((level for level in loyalty_levels if level['services_required'] > user_loyalty['services_completed']), None)
        
        services_needed = 0
        if next_level:
            services_needed = next_level['services_required'] - user_loyalty['services_completed']
        
        levels_data = []
        for level in loyalty_levels:
            is_current = level['level'] == user_loyalty['current_level']
            is_unlocked = user_loyalty['services_completed'] >= level['services_required']
            
            levels_data.append({
                'level': level['level'],
                'name': level['name'],
                'services_required': level['services_required'],
                'discount_percentage': level['discount_percentage'],
                'benefits': level.get('benefits', []),
                'color': level.get('color', '#CD7F32'),
                'is_current': is_current,
                'is_unlocked': is_unlocked
            })
        
        return JsonResponse({
            'success': True,
            'user_loyalty': user_loyalty,
            'levels': levels_data,
            'services_needed': services_needed
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error loading loyalty data.'
        })

@login_required
@require_POST
@csrf_exempt
def create_social_post(request):
    try:
        data = json.loads(request.body)
        platform = data.get('platform')
        message = data.get('message', '')
        
        platforms = {
            'facebook': 'Facebook',
            'instagram': 'Instagram',
            'twitter': 'Twitter',
            'linkedin': 'LinkedIn',
            'tiktok': 'TikTok'
        }
        
        platform_name = platforms.get(platform, platform)
        
        return JsonResponse({
            'success': True,
            'message': f'Post created successfully on {platform_name}!'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error creating social media post.'
        })

@login_required
def get_analytics_data(request):
    try:
        analytics_data = {
            'impressions': [1200, 1900, 3000, 5000, 2000, 3000, 4500],
            'engagements': [400, 600, 800, 1200, 900, 1100, 1500],
            'conversions': [50, 70, 100, 150, 120, 180, 200],
            'labels': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        }
        
        return JsonResponse({
            'success': True,
            'analytics': analytics_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error loading analytics data.'
        })