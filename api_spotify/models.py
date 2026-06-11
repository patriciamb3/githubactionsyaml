from django.db import models

class User(models.Model):
    username = models.CharField (max_length= 150, unique=True)
    email = models.EmailField (unique=True)
    canciones_favoritas=models.TextField(blank=True)
    artistas_favoritos=models.TextField(blank=True)
    
    class Meta:
        ordering = ['username']