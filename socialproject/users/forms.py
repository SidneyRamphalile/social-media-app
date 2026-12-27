from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from .models import Profile


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('photo',)
        # Plain file input (no "Currently: ... / Clear" clutter); data-preview shows the
        # chosen image before saving (see the script in base.html).
        widgets = {
            'photo': forms.FileInput(attrs={'data-preview': 'avatar-preview'}),
        }



class LoginForm(forms.Form):
    username = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'autocomplete': 'username', 'autofocus': True}))
    password = forms.CharField(max_length=100, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))

class UserRegistrationForm(forms.ModelForm):

    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name')

    def clean_email(self):
        # Password reset looks users up by email, so two accounts must not share one.
        email = self.cleaned_data['email']
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    # Django only runs field checks named clean_<fieldname>, so this must be
    # clean_password2 (it was check_password, which never ran).
    def clean_password2(self):
        password = self.cleaned_data.get('password')
        password2 = self.cleaned_data['password2']
        if password and password != password2:
            raise forms.ValidationError('Passwords do not match')
        # Apply the AUTH_PASSWORD_VALIDATORS from settings (length, common passwords, ...).
        password_validation.validate_password(password2)
        return password2
