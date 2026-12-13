from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': ' ',
            'autocomplete': 'email',
            'id': 'id_email',
        }),
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': ' ',
                'autocomplete': 'username',
                'id': 'id_username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'placeholder': ' ',
            'autocomplete': 'new-password',
            'id': 'id_password1',
            'data-password-meter': 'true',
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': ' ',
            'autocomplete': 'new-password',
            'id': 'id_password2',
        })
        self.fields['username'].label = 'Username'
        self.fields['email'].label = 'Email address'
        self.fields['password1'].label = 'Password'
        self.fields['password2'].label = 'Confirm password'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Profile.objects.get_or_create(user=user)
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={
            'placeholder': ' ',
            'autocomplete': 'username',
            'id': 'id_username',
        }),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'placeholder': ' ',
            'autocomplete': 'current-password',
            'id': 'id_password',
        }),
    )


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = (
            'age',
            'sex',
            'height_cm',
            'weight_kg',
            'activity_level',
            'goal',
            'target_rate',
            'dietary_preference',
        )
        labels = {
            'height_cm': 'Height (cm)',
            'weight_kg': 'Weight (kg)',
            'target_rate': 'Target rate (kg / week)',
            'dietary_preference': 'Dietary preference',
            'activity_level': 'Activity level',
        }
        widgets = {
            'age': forms.NumberInput(attrs={'min': 10, 'max': 120, 'placeholder': 'Age'}),
            'height_cm': forms.NumberInput(attrs={'step': '0.1', 'min': 50, 'max': 250, 'placeholder': 'e.g. 170'}),
            'weight_kg': forms.NumberInput(attrs={'step': '0.1', 'min': 20, 'max': 400, 'placeholder': 'e.g. 70'}),
            'target_rate': forms.NumberInput(attrs={'step': '0.1', 'min': 0, 'max': 2, 'placeholder': 'e.g. 0.5'}),
        }

    def clean_age(self):
        age = self.cleaned_data.get('age')
        if age is not None and (age < 10 or age > 120):
            raise forms.ValidationError('Enter a realistic age between 10 and 120.')
        return age

    def clean_target_rate(self):
        rate = self.cleaned_data.get('target_rate')
        goal = self.cleaned_data.get('goal')
        if goal == Profile.Goal.MAINTAIN:
            return rate
        if rate is not None and rate <= 0:
            raise forms.ValidationError('Target rate must be greater than 0 when losing or gaining.')
        return rate


class StyledPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(attrs={
            'placeholder': ' ',
            'autocomplete': 'email',
            'id': 'id_email',
        }),
    )


class StyledSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].label = 'New password'
        self.fields['new_password2'].label = 'Confirm new password'
        self.fields['new_password1'].widget.attrs.update({
            'placeholder': ' ',
            'autocomplete': 'new-password',
            'id': 'id_new_password1',
            'data-password-meter': 'true',
        })
        self.fields['new_password2'].widget.attrs.update({
            'placeholder': ' ',
            'autocomplete': 'new-password',
            'id': 'id_new_password2',
        })
