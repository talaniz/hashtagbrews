from django.urls import include, re_path
from django.contrib import admin

from homebrewdatabase import views

urlpatterns = [
    re_path(r'^admin/', admin.site.urls),
    re_path(r'^$', views.index, name='index'),
    re_path(r'^accounts/', include('accounts.urls'),),
    re_path(r'^beerdb/', include('homebrewdatabase.urls'),)
]
