from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('link/<int:pk>/edit/', views.LinkUpdateView.as_view(), name='link-edit'),
    path('link/<int:pk>/delete/', views.LinkDeleteView.as_view(), name='link-delete'),
    path('notes/', views.NoteListView.as_view(), name='note-list'),
    path('notes/new/', views.NoteCreateView.as_view(), name='note-create'),
    path('notes/<int:pk>/edit/', views.NoteUpdateView.as_view(), name='note-edit'),
    path('notes/<int:pk>/delete/', views.NoteDeleteView.as_view(), name='note-delete'),
    path('generate-links/', views.GenerateLinksView.as_view(), name='generate-links'),
    path('delete-all-links/', views.DeleteAllLinksView.as_view(), name='delete-all-links'),
    path('delete-selected-links/', views.DeleteSelectedLinksView.as_view(), name='delete-selected-links'),
    path('linkpad/<slug:slug>/', views.LinkRedirectView.as_view(), name='link-redirect'),
    path('<str:username>/', views.UserProfileView.as_view(), name='public_profile'),
    # For now, redirect root to dashboard
    path('', views.DashboardView.as_view(), name='index'), 
]
