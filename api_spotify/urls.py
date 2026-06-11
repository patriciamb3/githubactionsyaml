from django.urls import path
from .views import (
    UserListAPIView,
    UserDetailAPIView,
    UserDetailByUsernameAPIView,
    UsersByFavoriteSongAPIView,
    UsersByFavoriteArtistAPIView,
    RemoveFavoriteSongAPIView,
    RemoveFavoriteArtistAPIView,
    SpotifySearchView,
)

urlpatterns = [
    path('usuarios/', UserListAPIView.as_view(), name='user-list'),
    path('usuarios/<int:pk>/', UserDetailAPIView.as_view(), name='user-detail'),
    path('usuarios/username/<str:username>/', UserDetailByUsernameAPIView.as_view(), name='user-by-username'),
    path('usuarios/favoritas/cancion/', UsersByFavoriteSongAPIView.as_view(), name='users-by-song'),
    path('usuarios/favoritas/artista/', UsersByFavoriteArtistAPIView.as_view(), name='users-by-artist'),
    path('usuarios/favoritas/cancion/<int:pk>/', RemoveFavoriteSongAPIView.as_view(), name='remove-favorite-song'),
    path('usuarios/favoritas/artista/<int:pk>/', RemoveFavoriteArtistAPIView.as_view(), name='remove-favorite-artist'),
    path('buscar/', SpotifySearchView.as_view(), name='spotify-buscar'),
]
