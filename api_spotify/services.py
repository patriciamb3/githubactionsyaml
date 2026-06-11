import requests
import base64
from django.conf import settings

SPOTIFY_URL_TOKEN = 'https://accounts.spotify.com/api/token'
SPOTIFY_SEARCH_URL = 'https://api.spotify.com/v1/search'


def get_spotify_token():
    """
    Obtiene el token de Spotify usando Client Credentials Flow
    """
    client_id = settings.SPOTIFY_CLIENT_ID
    client_secret = settings.SPOTIFY_CLIENT_SECRET

    if not client_id or not client_secret:
        return None

    auth_str = f"{client_id}:{client_secret}"
    auth_base64 = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {"grant_type": "client_credentials"}

    try:
        response = requests.post(SPOTIFY_URL_TOKEN, headers=headers, data=data)
        response.raise_for_status()
        return response.json().get("access_token")
    except requests.exceptions.RequestException as e:
        print(f"Error obteniendo token Spotify: {e}")
        return None

def buscar_spotify(query, token, tipo):
    headers = {
        "Authorization": f"Bearer {token}"
    }

    params = {
        "q": query,
        "type": tipo,  
        "limit": 1
    }

    response = requests.get(
        SPOTIFY_SEARCH_URL,
        headers=headers,
        params=params
    )

    if response.status_code != 200:
        return {"error": "Error al buscar en Spotify"}

    data = response.json()

    if tipo == "track":
        return {
            "canciones": [
                {
                    "id": track["id"],
                    "nombre": track["name"],
                    "artista": track["artists"][0]["name"],
                    "album": track["album"]["name"],
                    "url": track["external_urls"]["spotify"]
                }
                for track in data.get("tracks", {}).get("items", [])
            ]
        }

    if tipo == "artist":
        return {
            "artistas": [
                {
                    "id": artist["id"],
                    "nombre": artist["name"],
                    "generos": artist["genres"],
                    "seguidores": artist["followers"]["total"],
                    "url": artist["external_urls"]["spotify"]
                }
                for artist in data.get("artists", {}).get("items", [])
            ]
        }
