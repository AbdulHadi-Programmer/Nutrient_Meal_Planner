
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('nutrition/', include('nutrition.urls')),
    path('tracking/', include('tracking.urls')),
]
