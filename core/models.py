from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_landlord = models.BooleanField(default=False)
    is_tenant = models.BooleanField(default=True)

class Room(models.Model):
    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rooms')
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=100) 
    price = models.IntegerField()
    description = models.TextField()
    amenities = models.TextField(help_text="e.g., WiFi, Parking, Solar Water")

    contact_number = models.CharField(max_length=20, help_text="Landlord's Phone No.", default="")

    
    image = models.ImageField(upload_to='room_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # NEW FIELD: Tracks if the room is currently available to the public
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.location}"

    def get_combined_features(self):
        """
        WEIGHTING LOGIC:
        We repeat the location 3 times to increase its 'Term Frequency' (TF).
        This tells the TF-IDF algorithm that 'Location' is 3x more important 
        than other words.
        """
        # 1. Standardize location text
        loc_weight = (self.location + " ") * 3  # e.g., "Koteshwor Koteshwor Koteshwor"
        
        # 2. Extract District from description (if present) and weight it
        district_weight = ""
        if "Kathmandu" in self.description:
            district_weight = "Kathmandu " * 2
        elif "Lalitpur" in self.description:
            district_weight = "Lalitpur " * 2
        elif "Bhaktapur" in self.description:
            district_weight = "Bhaktapur " * 2

        # 3. Return the weighted "Soup"
        return f"{loc_weight} {district_weight} {self.title} {self.amenities} {self.description}"
    
    
class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)
    body = models.TextField(blank=True) # Make blank=True so users can send JUST a photo
    
    # --- NEW FIELD FOR PHOTOS/VIDEOS ---
    attachment = models.FileField(upload_to='chat_attachments/', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender} to {self.recipient}"
    
    class Meta:
        ordering = ['-created_at']

    # NEW MODEL FOR MULTIPLE PHOTOS
class RoomImage(models.Model):
    # This links the photo to a specific Room. 
    # 'related_name' allows us to do room.additional_images.all()
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='additional_images')
    image = models.ImageField(upload_to='room_gallery/')
    
    def __str__(self):
        return f"Gallery image for {self.room.title}"

        # --- USER PROFILE MODEL ---
class Profile(models.Model):
    JOB_CHOICES = [
        ('Student', 'Student'),
        ('IT', 'IT Professional'),
        ('Doctor', 'Doctor / Medical'),
        ('Engineer', 'Engineer'),
        ('Teacher', 'Teacher / Academic'),
        ('Business', 'Business Owner'),
        ('Govt', 'Government Service'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(default='default.jpg', upload_to='profile_pics')
    
    # Trust Building Fields
    job_category = models.CharField(max_length=20, choices=JOB_CHOICES, default='Other')
    profession_title = models.CharField(max_length=100, blank=True, help_text="e.g. Senior Software Engineer at Google")
    bio = models.TextField(blank=True, max_length=500, help_text="Share your background, habits, or why you are a good tenant.")
    
    # Optional: Phone number if not already in User model
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f'{self.user.username} Profile'

# --- SIGNALS (Auto-create profile when User registers) ---
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

# --- UPDATE THIS SECTION AT THE BOTTOM OF core/models.py ---

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    # Try to save the profile. If it doesn't exist, create it!
    try:
        instance.profile.save()
    except:
        Profile.objects.create(user=instance)