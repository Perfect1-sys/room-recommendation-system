from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    
    # --- UPDATE THIS LINE ---
    path('logout/', views.logout_view, name='logout'), 
    # ------------------------
    path('room/<int:room_id>/', views.room_detail, name='room_detail'),
    
    path('search/', views.search_rooms, name='search'),
    path('add-room/', views.add_room, name='add_room'),
    path('delete-room/<int:room_id>/', views.delete_room, name='delete_room'),
    path('edit-room/<int:room_id>/', views.edit_room, name='edit_room'),
    path('toggle-role/', views.toggle_role, name='toggle_role'),
    path('become-landlord/', views.become_landlord, name='become_landlord'),
    path('inbox/', views.inbox, name='inbox'),
    path('send-message/<int:recipient_id>/', views.send_message, name='send_message'),
    path('send-message/<int:recipient_id>/<int:room_id>/', views.send_message, name='send_message_room'),
    # 1. Main Inbox (No chat selected)
    path('inbox/', views.inbox, name='inbox'),
    
    # 2. Inbox with an Active Chat selected
    path('inbox/<int:active_user_id>/<int:active_room_id>/', views.inbox, name='inbox_chat'),
    
    # 3. The path used by the "Contact Host" button on the room detail page
    path('send-message/<int:recipient_id>/<int:room_id>/', views.send_message, name='send_message_room'),
    path('toggle-status/<int:room_id>/', views.toggle_room_status, name='toggle_room_status'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<int:user_id>/', views.profile_view, name='profile_view'),
]