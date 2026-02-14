from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForm(UserCreationForm):
    # Checkbox to determine user role
    is_landlord = forms.BooleanField(required=False, label="I am a Landlord (I want to rent out rooms)")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'is_landlord')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['is_landlord']:
            user.is_landlord = True
            user.is_tenant = False
        else:
            user.is_tenant = True  # Default is Tenant
        if commit:
            user.save()
        return user