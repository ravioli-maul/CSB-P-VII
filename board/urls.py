from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('blaze/<int:blaze_id>/', views.blaze, name='blaze'),
    path('fire/<int:fire_id>/', views.fire, name='fire'),
]
