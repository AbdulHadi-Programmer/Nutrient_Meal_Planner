from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import (
    LoginForm,
    ProfileForm,
    SignUpForm,
    StyledPasswordResetForm,
    StyledSetPasswordForm,
)
from .models import Profile


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('dashboard')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Welcome to Mellow Meals — your account is ready.')
        return response


class UserLoginView(LoginView):
    form_class = LoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('dashboard')


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('login')


class UserPasswordResetView(PasswordResetView):
    form_class = StyledPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = StyledSetPasswordForm
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'


def _profile_insights(profile):
    required = [
        ('age', 'Age'),
        ('sex', 'Sex'),
        ('height_cm', 'Height'),
        ('weight_kg', 'Weight'),
        ('activity_level', 'Activity level'),
        ('goal', 'Goal'),
    ]
    filled = sum(1 for field, _ in required if getattr(profile, field))
    total = len(required)
    missing = [label for field, label in required if not getattr(profile, field)]
    completion_pct = int(round((filled / total) * 100)) if total else 0

    bmi = None
    bmi_label = None
    if profile.height_cm and profile.weight_kg:
        height_m = float(profile.height_cm) / 100
        if height_m > 0:
            bmi = round(float(profile.weight_kg) / (height_m ** 2), 1)
            if bmi < 18.5:
                bmi_label = 'Underweight range'
            elif bmi < 25:
                bmi_label = 'Healthy range'
            elif bmi < 30:
                bmi_label = 'Overweight range'
            else:
                bmi_label = 'Higher range'

    return {
        'completion_pct': completion_pct,
        'missing_fields': missing,
        'bmi': bmi,
        'bmi_label': bmi_label,
    }


@login_required
def dashboard_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    insights = _profile_insights(profile)
    return render(request, 'accounts/dashboard.html', {
        'profile': profile,
        **insights,
    })


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been saved.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'profile': profile,
    })
