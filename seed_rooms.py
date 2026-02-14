import os
import django
import random

# 1. SETUP DJANGO ENVIRONMENT
# This allows us to run this script outside the shell
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'room_finder.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import Room, Profile

# GET THE CORRECT USER MODEL (Fixes the "Manager isn't available" error)
User = get_user_model()

def run_seed():
    # 2. SETUP LANDLORD
    landlord, created = User.objects.get_or_create(username='auto_landlord_200')
    if created:
        landlord.set_password('password123')
        landlord.save()
        # Try/Except to handle if profile already exists from previous runs
        try:
            Profile.objects.get_or_create(user=landlord, defaults={'job_category': 'Business'})
        except:
            pass

    print(f"Assigning 200+ rooms to: {landlord.username}...")

    # 3. EXPANDED DATA LISTS
    LOCATIONS = [
        'Baneshwor', 'Baneshwor', 'Baneshwor', 'Baneshwor', 
        'Koteshwor', 'Koteshwor', 'Koteshwor',
        'Satdobato', 'Satdobato', 'Satdobato',
        'Balaju', 'Balaju',
        'Kalanki', 'Kalanki',
        'Putalisadak', 'Maitidevi', 'Thamel', 'Lalitpur', 'Bhaktapur', 'Chabahil', 
        'Gongabu', 'Samakhusi', 'Tokha', 'Lagankhel', 'Jawalakhel'
    ]

    AMENITIES_POOL = ['WiFi', 'Parking', 'Balcony', 'Water Supply', 'Kitchen', 'Geyser', 'Security Guard', 'Backup Light', 'Terrace']

    TITLES = [
        "Sunny Room", "Cozy Single Room", "Spacious Flat", "2BHK Apartment", 
        "Budget Room", "Premium Suite", "Quiet Study Space", "Shared Flat", 
        "Modern Studio", "Family Flat", "Office Space", "Rooftop Room"
    ]

    ADJECTIVES = ["Peaceful", "Crowded", "Sunny", "Cheapest", "Luxury", "Newly Built", "Traditional", "Secure"]

    # 4. GENERATION LOOP (220 Rooms)
    rooms_to_create = []

    for i in range(220): 
        
        loc = random.choice(LOCATIONS)
        title_base = random.choice(TITLES)
        adj = random.choice(ADJECTIVES)
        
        selected_amenities = random.sample(AMENITIES_POOL, random.randint(1, 5))
        amenities_str = ", ".join(selected_amenities)
        
        base_price = random.randint(3500, 18000)
        if "Flat" in title_base or "Apartment" in title_base:
            base_price += 8000
        if loc in ['Baneshwor', 'Putalisadak', 'Thamel', 'Jawalakhel']:
            base_price += 2500
        
        desc = (
            f"A {adj.lower()} property located in the heart of {loc}. "
            f"It is perfect for {random.choice(['students', 'families', 'couples', 'professionals'])}. "
            f"Features include {amenities_str}. "
            f"Nearby: {random.choice(['Bus Stop', 'Supermarket', 'Hospital', 'College'])}. "
            f"Water is available {random.choice(['24 hours', 'morning and evening'])}."
        )

        room = Room(
            landlord=landlord,
            title=f"{adj} {title_base} in {loc}",
            location=loc,
            price=base_price,
            amenities=amenities_str,
            description=desc,
            contact_number=f"98{random.randint(10000000, 99999999)}",
            is_active=True
        )
        rooms_to_create.append(room)

    # 5. BULK CREATE
    Room.objects.bulk_create(rooms_to_create)

    print(f"✅ SUCCESS: Created {len(rooms_to_create)} new rooms!")
    print(f"Total rooms in database: {Room.objects.count()}")

if __name__ == '__main__':
    run_seed()