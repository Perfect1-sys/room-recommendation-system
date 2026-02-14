VALID_LOCATIONS = [

    "thamel", "new road", "asan", "indra chowk", "putalisadak", "dillibazar", "bagbazar", 

        "anamnagar", "maitidevi", "gyaneshwor", "chabahil", "mitrapark", 

        "sinamangal", "tinkune", "koteshwor", "baneshwor", "new baneshwor", "old baneshwor",

        "kalimati", "teku", "balkhu", "tripureshwor", "kalanki", "kuleshwor", "balaju", 

        "lainchaur", "lazimpat", "maharajgunj", "chakrapath", "samakhusi", "gongabu", 

        "machhapokhari", "tokha", "budhanilkantha", "bansbari", "basundhara", 

        "dhumbarahi", "narayan gopal chowk", "jawalakhel", "lagankhel", "pulchowk", "kumaripati", "kupondole", 

        "sanepa", "satdobato", "imadol", "gwarko", "tikathali", "bhaisepati", 

        "godawari", "suryabinayak", "thimi", "lokanthali", "radhe radhe", "dudhpati", "jagati"

]

VALID_AMENITIES = [
    "WiFi", "24hr Water", "Hot Water/Solar", "Parking (Bike)", "Parking (Car)",
    "Kitchen", "Attached Bathroom", "Balcony", "Rooftop Access", "Fully Furnished"
]
import re
from django.contrib import messages # To show error alerts
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Room
from .utils import get_recommendations
from .forms import SignUpForm
# --- ensure this is imported at the top ---
from django.contrib.auth import logout
from .utils import get_recommendations
from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, Message
from django.contrib.auth import get_user_model
User = get_user_model()
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Room, Message, RoomImage  # Add RoomImage here
from django.contrib import messages
from .models import Room, Message
from django.db.models import Q
from .models import Room, Message, RoomImage, Profile
from collections import defaultdict

# 1. Registration View (New)
def register(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Auto-login after signup
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'registration/register.html', {'form': form})

# 2. Home Page View
# def home(request):
#     # Public: Show recent 3 rooms to everyone
#     recent_rooms = Room.objects.all().order_by('-created_at')[:3]
    
#     # Private: If Landlord, find THEIR rooms to manage
#     my_rooms = None
#     if request.user.is_authenticated and request.user.is_landlord:
#         my_rooms = Room.objects.filter(landlord=request.user).order_by('-created_at')
        
#     return render(request, 'core/home.html', {
#         'recent_rooms': recent_rooms, 
#         'my_rooms': my_rooms
#     })
def home(request):
    active_role = request.session.get('active_role', 'tenant')

    # PUBLIC: Only show ACTIVE rooms in recent listings
    recent_rooms = Room.objects.filter(is_active=True).order_by('-created_at')[:3]
    
    # LANDLORD: Split rooms into Active and Inactive
    active_rooms = None
    inactive_rooms = None
    
    if request.user.is_authenticated and active_role == 'landlord':
        my_rooms = Room.objects.filter(landlord=request.user).order_by('-created_at')
        active_rooms = my_rooms.filter(is_active=True)
        inactive_rooms = my_rooms.filter(is_active=False)
        
    return render(request, 'core/home.html', {
        'recent_rooms': recent_rooms, 
        'active_rooms': active_rooms,
        'inactive_rooms': inactive_rooms,
        'active_role': active_role
    })

# 3. Search View (Tenant Logic)
# Make sure VALID_AMENITIES is defined at the top of your file (as done previously)

@login_required
def search_rooms(request):
    if request.method == 'GET':
        return render(request, 'core/search.html', {
            'locations': sorted(VALID_LOCATIONS),
            'amenities_list': VALID_AMENITIES 
        })

    if request.method == 'POST':
        # Get Form Data
        location = request.POST.get('location', '')
        min_budget = request.POST.get('min_budget')
        max_budget = request.POST.get('max_budget')
        custom_text = request.POST.get('query', '')  
        
        # Get the LIST of amenities (e.g., ['WiFi', 'Parking'])
        selected_amenities = request.POST.getlist('amenities') 
        
        # Create string for AI (e.g., "WiFi Parking")
        amenities_str = " ".join(selected_amenities)         
        
        # Build Query String
        final_query = f"{location} {amenities_str} {custom_text}".strip()
        
        # --- CALL UTILS FUNCTION ---
        exact_rooms, recommended_rooms = get_recommendations(
            user_requirements_text=final_query, 
            location_filter=location,
            min_price=min_budget, 
            max_price=max_budget,
            required_amenities=selected_amenities  # <-- PASS THE LIST HERE
        )
        
        return render(request, 'core/results.html', {
            'exact_rooms': exact_rooms,
            'recommended_rooms': recommended_rooms,
            'query': final_query,
            'search_location': location
        })
# 4. Add Room View (Landlord Logic)
@login_required
def add_room(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        location = request.POST.get('location')
        price = request.POST.get('price')
        contact = request.POST.get('contact_number')
        description = request.POST.get('description')
        
        # 1. Get the SINGLE Cover Photo
        image = request.FILES.get('image') 
        
        # Amenities logic (Keep your existing checkbox logic here)
        selected_amenities = request.POST.getlist('amenities')
        other_amenities = request.POST.get('other_amenities', '').strip()
        if other_amenities:
            extras = [x.strip() for x in other_amenities.split(',')]
            selected_amenities.extend(extras)
        final_amenities_str = ", ".join(selected_amenities)

        # Phone validation...
        import re
        if not re.match(r'^9\d{9}$', contact):
            messages.error(request, "Invalid Phone Number!")
            return render(request, 'core/add_room.html', {'locations': sorted(VALID_LOCATIONS), 'amenities_list': VALID_AMENITIES})

        # 2. Save the Main Room (Cover photo goes here)
        new_room = Room.objects.create(
            landlord=request.user,
            title=title,
            location=location,
            price=price,
            amenities=final_amenities_str,
            description=description,
            contact_number=contact,
            image=image  # The cover photo
        )

        # --- NEW: Save Multiple Gallery Photos ---
        # Get the LIST of files uploaded in the 'room_photos' input
        room_photos = request.FILES.getlist('room_photos')
        for photo in room_photos:
            # Create a new RoomImage in the database for every photo uploaded
            RoomImage.objects.create(room=new_room, image=photo)

        messages.success(request, "Room posted successfully with gallery!")
        return redirect('home')

    return render(request, 'core/add_room.html', {
        'locations': sorted(VALID_LOCATIONS),
        'amenities_list': VALID_AMENITIES
    })
# 5. Logout View (New)
def logout_view(request):
    logout(request) # This logs the user out
    return render(request, 'registration/logout.html')

# @login_required
# def add_room(request):
#     if request.method == 'POST':
#         Room.objects.create(
#             landlord=request.user,
#             title=request.POST.get('title'),
#             location=request.POST.get('location'),
#             price=request.POST.get('price'),
#             amenities=request.POST.get('amenities'),
#             description=request.POST.get('description'),
            
#             # --- Capture the Contact Number ---
#             contact_number=request.POST.get('contact_number'),
#             # ----------------------------------
            
#             image=request.FILES.get('image')
#         )
#         return redirect('home')
#     return render(request, 'core/add_room.html')



from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth.decorators import login_required

# ... other views ...

def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    return render(request, 'core/room_detail.html', {'room': room})

@login_required
def delete_room(request, room_id):
    # Fetch the room or show 404 error
    room = get_object_or_404(Room, id=room_id)
    
    # Security Check: Is the logged-in user the owner?
    if request.user == room.landlord:
        room.delete()
        
    return redirect('home')

@login_required
def edit_room(request, room_id):
    # 1. Fetch the room (or error if not found)
    room = get_object_or_404(Room, id=room_id)

    # 2. Security Check: Only the Landlord who owns it can edit it
    if request.user != room.landlord:
        return redirect('home')

    if request.method == 'POST':
        # 3. Update Text Fields
        room.title = request.POST.get('title')
        room.location = request.POST.get('location')
        room.price = request.POST.get('price')
        room.amenities = request.POST.get('amenities')
        room.description = request.POST.get('description')
        room.contact_number = request.POST.get('contact_number')
        
        # 4. Update Image (Only if a new one is uploaded)
        if request.FILES.get('image'):
            room.image = request.FILES.get('image')
            
        room.save()
        messages.success(request, "Room details updated successfully!")
        return redirect('home')

    # 5. Render the form with existing data
    return render(request, 'core/edit_room.html', {'room': room})

@login_required
def toggle_role(request):
    """Switches the user's session role between 'tenant' and 'landlord'."""
    current_role = request.session.get('active_role', 'tenant')
    
    if current_role == 'tenant':
        # Only allow switching to landlord if they are actually a landlord
        if request.user.is_landlord:
            request.session['active_role'] = 'landlord'
            messages.success(request, "Switched to Landlord Mode 🏠")
        else:
            # If they aren't a landlord yet, send them to the upgrade page
            return redirect('become_landlord')
    else:
        request.session['active_role'] = 'tenant'
        messages.success(request, "Switched to Tenant Mode 🔍")
        
    return redirect('home')

@login_required
def become_landlord(request):
    """Upgrades a standard user to a landlord."""
    request.user.is_landlord = True
    request.user.save()
    
    # Automatically switch them to landlord mode
    request.session['active_role'] = 'landlord'
    messages.success(request, "Congratulations! You can now post rooms.")
    return redirect('add_room')


@login_required
def inbox(request, active_user_id=None, active_room_id=None):
    user = request.user
    
    # 1. FETCH ALL MESSAGES
    all_messages = Message.objects.filter(Q(sender=user) | Q(recipient=user)).select_related('sender', 'recipient', 'room').order_by('-created_at')
    
    # 2. GROUP BY ROOM
    # Structure: { room_id: { 'room': room_obj, 'chats': [list_of_chat_data] } }
    grouped_chats = defaultdict(lambda: {'room': None, 'chats': []})
    
    seen_identifiers = set() # To track unique (User, Room) combos
    
    for msg in all_messages:
        other_user = msg.recipient if msg.sender == user else msg.sender
        room = msg.room
        
        # Identifier ensures we don't duplicate the same person in the same room list
        identifier = (other_user.id, room.id if room else 'no-room')
        
        if identifier not in seen_identifiers:
            seen_identifiers.add(identifier)
            
            chat_data = {
                'other_user': other_user,
                'room': room,
                'last_message': msg,
                'unread': not msg.is_read and msg.recipient == user
            }
            
            # Key for grouping (Use 'General' for no-room messages)
            group_key = room.id if room else 'general'
            
            if room:
                grouped_chats[group_key]['room'] = room
            else:
                grouped_chats[group_key]['room'] = 'General Inquiries'
                
            grouped_chats[group_key]['chats'].append(chat_data)

    # Convert to a standard dict for the template
    grouped_chats = dict(grouped_chats)

    # 3. HANDLE ACTIVE CHAT (RIGHT PANE) - Unchanged Logic
    active_chat_messages = []
    active_other_user = None
    active_room = None
    
    if active_user_id:
        active_other_user = get_object_or_404(User, id=active_user_id)
        # Handle '0' for no-room general chats
        if active_room_id != 0:
            active_room = get_object_or_404(Room, id=active_room_id)
            
        active_chat_messages = Message.objects.filter(
            (Q(sender=user, recipient=active_other_user) | Q(sender=active_other_user, recipient=user)),
            room=active_room
        ).order_by('created_at')
        
        active_chat_messages.filter(recipient=user, is_read=False).update(is_read=True)

    # 4. SEND NEW MESSAGE - Unchanged Logic
    if request.method == 'POST' and active_other_user:
        body = request.POST.get('body', '').strip()
        attachment = request.FILES.get('attachment')
        if body or attachment:
            Message.objects.create(
                sender=user, recipient=active_other_user, room=active_room,
                body=body, attachment=attachment
            )
            return redirect('inbox_chat', active_user_id=active_user_id, active_room_id=active_room_id or 0)

    return render(request, 'core/inbox.html', {
        'grouped_chats': grouped_chats, # <-- NEW VARIABLE
        'active_messages': active_chat_messages,
        'active_other_user': active_other_user,
        'active_room': active_room,
    })

@login_required
def send_message(request, recipient_id, room_id):
    """ Used when clicking 'Contact Host' from the Room Detail page. """
    recipient = get_object_or_404(User, id=recipient_id)
    room = get_object_or_404(Room, id=room_id)
        
    if request.method == 'POST':
        body = request.POST.get('body')
        if body:
            Message.objects.create(sender=request.user, recipient=recipient, room=room, body=body)
            # Redirect straight into the new WhatsApp-style chat interface
            return redirect('inbox_chat', active_user_id=recipient.id, active_room_id=room.id)
            
    return redirect('room_detail', room_id=room.id)

@login_required
def toggle_room_status(request, room_id):
    """Switches a room between Active and Inactive (Booked)"""
    room = get_object_or_404(Room, id=room_id)
    
    # Security check: Only the owner can do this
    if request.user == room.landlord:
        room.is_active = not room.is_active # Flips True to False, or False to True
        room.save()
        
        if room.is_active:
            messages.success(request, f"'{room.title}' is now ACTIVE and visible to tenants.")
        else:
            messages.warning(request, f"'{room.title}' marked as BOOKED. It is now hidden from searches.")
            
    return redirect('home')

# Add 'Profile' to imports


@login_required
def profile_view(request, user_id):
    """View ANY user's profile (public view)"""
    profile_user = get_object_or_404(User, id=user_id)
    return render(request, 'core/profile.html', {'profile_user': profile_user})

@login_required
def edit_profile(request):
    """Edit MY profile (Self-healing: Creates profile if missing)"""
    user = request.user
    
    # --- THE FIX: Create a profile if one doesn't exist yet ---
    # This prevents the "User has no profile" crash for old accounts
    Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        # Update User data (Name/Email)
        user.username = request.POST.get('username', user.username)
        user.email = request.POST.get('email', user.email)
        user.save()

        # Update Profile data
        # We use .get() here because we know it exists now
        profile = user.profile 
        profile.job_category = request.POST.get('job_category')
        profile.profession_title = request.POST.get('profession_title')
        profile.bio = request.POST.get('bio')
        profile.phone = request.POST.get('phone')
        
        if request.FILES.get('image'):
            profile.image = request.FILES.get('image')
            
        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile_view', user_id=user.id)

    return render(request, 'core/edit_profile.html', {
        'job_choices': Profile.JOB_CHOICES
    })