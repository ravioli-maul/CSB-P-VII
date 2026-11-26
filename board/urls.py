from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('blaze/<int:blaze_id>/', views.blaze, name='blaze'),
    path('fires/', views.all_fires, name='all_fires'),
    path('my-fires/', views.my_fires, name='my_fires'),
    path('search/', views.search, name='search'),
    path('fire/new/', views.new_fire, name='new_fire'),
    path('fire/<int:fire_id>/', views.fire, name='fire'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('manage/', views.manage, name='manage'),
    path('manage/blaze/new/', views.create_blaze, name='create_blaze'),
    path('manage/fires/', views.manage_fires, name='manage_fires'),
    path('manage/fires/<int:fire_id>/hidden/', views.set_fire_hidden, name='set_fire_hidden'),
    path('manage/fires/<int:fire_id>/flames/', views.manage_flames, name='manage_flames'),
    path('manage/flames/<int:flame_id>/hidden/', views.set_flame_hidden, name='set_flame_hidden'),
    path('manage/flamers/', views.manage_flamers, name='manage_flamers'),
    path('manage/flamers/<int:flamer_id>/hidden/', views.set_profile_hidden, name='set_profile_hidden'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
