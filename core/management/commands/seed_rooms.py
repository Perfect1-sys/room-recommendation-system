import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Room

User = get_user_model()

class Command(BaseCommand):
    help = "Seeds the database with rooms including phone numbers"

    def handle(self, *args, **kwargs):
        self.stdout.write("Clearing old data...")
        # Optional: Delete old rooms so you don't have duplicates
        Room.objects.all().delete() 

        self.stdout.write("Seeding new data...")

        landlord, _ = User.objects.get_or_create(
            username='test_landlord',
            defaults={'email': 'landlord@example.com', 'is_landlord': True}
        )
        landlord.set_password('password123')
        landlord.save()

        # Locations Data
        locations_kathmandu = [
            "Thamel", "New Road", "Asan", "Putalisadak", "Dillibazar", "Bagbazar", 
            "Anamnagar", "Maitidevi", "Gyaneshwor", "Chabahil", "Mitrapark", 
            "Sinamangal", "Tinkune", "Koteshwor", "Baneshwor", "Kalimati", "Teku", 
            "Balkhu", "Tripureshwor", "Kalanki", "Balaju", "Lazimpat", "Maharajgunj", 
            "Chakrapath", "Samakhusi", "Gongabu", "Tokha", "Budhanilkantha", 
            "Basundhara", "Dhumbarahi"
        ]
        locations_lalitpur = [
            "Jawalakhel", "Lagankhel", "Pulchowk", "Kumaripati", "Kupondole", 
            "Sanepa", "Satdobato", "Imadol", "Gwarko", "Bhaisepati"
        ]
        locations_bhaktapur = ["Suryabinayak", "Thimi", "Lokanthali", "Radhe Radhe"]

        all_locations = []
        for loc in locations_kathmandu: all_locations.append((loc, "Kathmandu"))
        for loc in locations_lalitpur: all_locations.append((loc, "Lalitpur"))
        for loc in locations_bhaktapur: all_locations.append((loc, "Bhaktapur"))

        amenity_options = ["WiFi", "Parking", "24hr Water", "Solar Heater", "Kitchen", "Attached Bathroom", "Balcony", "Garden"]
        adjectives = ["Sunny", "Spacious", "Quiet", "Affordable", "Modern", "Cozy", "Student-friendly"]
        
        for i in range(60):
            place, district = random.choice(all_locations)
            chosen_amenities = random.sample(amenity_options, k=random.randint(2, 5))
            amenities_str = ", ".join(chosen_amenities)
            title_adj = random.choice(adjectives)
            title = f"{title_adj} Room in {place}"
            price = random.randrange(4000, 25000, 500)
            
            # --- NEW: Generate Random Phone Number ---
            # Generates a number like 9841527384
            phone = f"98{random.randint(40000000, 69999999)}"
            # -----------------------------------------

            desc = (
                f"A {title_adj.lower()} room available for rent in {place}, {district}. "
                f"Features include {amenities_str}. "
                f"Suitable for students. Call me at {phone}."
            )

            Room.objects.create(
                landlord=landlord,
                title=title,
                location=place,
                price=price,
                amenities=amenities_str,
                description=desc,
                contact_number=phone  # Saving to the new field
            )

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {Room.objects.count()} rooms with phone numbers!"))