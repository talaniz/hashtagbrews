from django.urls import re_path

from . import views

# TODO: organize urls to make them more readable. Sort by name, ingredient

urlpatterns = [
    re_path(r'^delete/(?P<pk>[0-9]+)/hops/$', views.deletehops, name='deletehops'),
    re_path(r'^edit/(?P<pk>[0-9]+)/hops/$', views.updatehops, name='updatehops'),
    re_path(r'^edit/(?P<pk>[0-9]+)/grains/$', views.updategrains, name='updategrains'),
    re_path(r'^edit/(?P<pk>[0-9]+)/yeasts/$', views.updateyeasts, name='updateyeasts'),
    re_path(r'^delete/(?P<pk>[0-9]+)/grains/$', views.deletegrains, name='deletegrains'),
    re_path(r'^delete/(?P<pk>[0-9]+)/yeasts/$', views.deleteyeasts, name='deleteyeasts'),
    re_path(r'^$', views.homebrewmain, name='beerdb_main'),
    re_path(r'^hops/$', views.hops, name='hops_list'),
    re_path(r'^add/hops/$', views.addhops, name='addhops'),
    re_path(r'^grains/$', views.grains, name='grains_list'),
    re_path(r'^add/grains/$', views.addgrains, name='addgrains'),
    re_path(r'^yeasts/$', views.yeasts, name='yeasts_list'),
    re_path(r'^add/yeasts/$', views.addyeasts, name='addyeasts'),
]
