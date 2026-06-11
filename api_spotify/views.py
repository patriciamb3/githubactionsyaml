from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializers import UserSerializer
from .services import get_spotify_token, buscar_spotify


class UserListAPIView(APIView):
    def get(self, request): 
        users = User.objects.all() 
        serializer = UserSerializer(users, many=True)   
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):   
        serializer = UserSerializer(data=request.data) 
        if serializer.is_valid():
            serializer.save()
            return Response (serializer.data, status=status.HTTP_201_CREATED)
        return Response (serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class UserDetailAPIView(APIView):
    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except User.DoesNotExist:
            return None
    def get(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response ({'error':'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)
    
    def put (self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response ({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = UserSerializer (user, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response (serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch (self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response ({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        
        nueva_cancion = request.data.get('canciones_favoritas')
        if nueva_cancion and user.canciones_favoritas:
            request.data['canciones_favoritas'] = f"{user.canciones_favoritas}, {nueva_cancion}"
        serializer = UserSerializer (user, data=request.data, partial=True)

        nuevo_artista = request.data.get('artistas_favoritos')
        if nuevo_artista and user.artistas_favoritos:
            request.data['artistas_favoritos'] = f"{user.artistas_favoritos}, {nuevo_artista}"
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response (serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        user = self.get_object(pk)
        if not user:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class RemoveFavoriteSongAPIView(APIView):
    # Cambiamos post por delete
    def delete(self, request, pk): 
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'error': 'Usuario no existe'}, status=404)
            
        cancion_borrar = request.data.get('cancion')
        
        if user.canciones_favoritas and cancion_borrar:
            lista = [c.strip() for c in user.canciones_favoritas.split(',') if c.strip()]
            if cancion_borrar in lista:
                lista.remove(cancion_borrar)
                user.canciones_favoritas = ", ".join(lista)
                user.save()
                return Response({"info": "Canción borrada"}, status=status.HTTP_200_OK)
        
        return Response({"error": "Canción no encontrada"}, status=400)
        
class RemoveFavoriteArtistAPIView(APIView):
    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(status=404)
            
        artista_borrar = request.data.get('artista')
        
        if user.artistas_favoritos and artista_borrar:
            lista = [c.strip() for c in user.artistas_favoritos.split(',') if c.strip()]
            
            if artista_borrar in lista:
                lista.remove(artista_borrar)
                user.artistas_favoritos = ", ".join(lista)
                user.save()
                
                return Response({
                    "artista_eliminado": artista_borrar, 
                    "favoritos_restantes": user.artistas_favoritos
                }, status=status.HTTP_200_OK)
        
        return Response({"error": "No se encontró la canción"}, status=400)
    
class UserDetailByUsernameAPIView(APIView):
    def get_object (self, username):
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            return None
        
    def get (self, request, username):
        user = self.get_object(username)
        if not user:
            return Response ({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response (UserSerializer(user).data, status=status.HTTP_200_OK)

class UsersByFavoriteSongAPIView(APIView):
    def get(self, request):
        cancion_buscada = request.query_params.get('cancion')
        
        if not cancion_buscada:
            return Response({"error": "Debes introducir la canción de nuevo"}, status=status.HTTP_400_BAD_REQUEST)

        users = User.objects.filter(canciones_favoritas__icontains=cancion_buscada)
        
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class UsersByFavoriteArtistAPIView(APIView):
    def get(self, request):
        artista_buscado = request.query_params.get('nombre')
        
        if not artista_buscado:
            return Response({"error": "Debes indicar el nombre de un artista"}, status=400)

        usuarios_artista_buscado = User.objects.filter(artistas_favoritos__icontains=artista_buscado)
        
        serializer = UserSerializer(usuarios_artista_buscado, many=True)
        
        return Response({
            "artista_buscado": artista_buscado,
            "total_usuarios_encontrados": usuarios_artista_buscado.count(),
            "usuarios": serializer.data
        }, status=status.HTTP_200_OK)
    
class SpotifySearchView(APIView):
    def get(self, request):
        query = request.query_params.get('q')
        tipo = request.query_params.get('type', 'track')

        if not query:
            return Response(
                {"error": "Falta el parámetro de búsqueda 'q'"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if tipo not in ['track', 'artist']:
            return Response(
                {"error": "El parámetro 'type' debe ser 'track' o 'artist'"},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = get_spotify_token()
        if not token:
            return Response(
                {"error": "No se pudo obtener el token de Spotify"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        resultados = buscar_spotify(query, token, tipo)
        return Response(resultados, status=status.HTTP_200_OK)
    