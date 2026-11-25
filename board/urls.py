from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('blaze/<int:blaze_id>/', views.blaze, name='blaze'),
    path('fire/<int:fire_id>/', views.fire, name='fire'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
