from django.urls import path

from finance import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/new/', views.CategoryCreateView.as_view(), name='category-create'),
    path('spending/', views.SpendingEntryListView.as_view(), name='spending-entry-list'),
    path(
        'spending/new/',
        views.SpendingEntryCreateView.as_view(),
        name='spending-entry-create',
    ),
    path(
        'spending/<int:pk>/edit/',
        views.SpendingEntryUpdateView.as_view(),
        name='spending-entry-update',
    ),
    path(
        'spending/<int:pk>/delete/',
        views.SpendingEntryDeleteView.as_view(),
        name='spending-entry-delete',
    ),
    path('dashboard/', views.dashboard_current_month, name='dashboard'),
    path('dashboard/<int:year>/<int:month>/', views.dashboard, name='dashboard-month'),
]
