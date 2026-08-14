from django.urls import path

from finance import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/new/', views.CategoryCreateView.as_view(), name='category-create'),
]
