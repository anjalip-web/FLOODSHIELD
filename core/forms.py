from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


class UserRegisterForm(UserCreationForm):

    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=[
            ('CITIZEN', 'Citizen'),
            ('VOLUNTEER', 'Volunteer'),
            ('CAMP_MANAGER', 'Camp Manager'),
        ],
        required=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'role',
            'password1',
            'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

        return user