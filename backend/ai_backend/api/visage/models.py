from django.db import models
import os


class KnownFace(models.Model):
    """Modèle pour stocker les visages connus dans la base de données"""
    name = models.CharField(max_length=100, verbose_name="Nom de la personne")
    face_encoding = models.BinaryField(verbose_name="Encodage du visage")
    image = models.ImageField(upload_to='known_faces/', verbose_name="Image du visage")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Visage connu"
        verbose_name_plural = "Visages connus"

    def __str__(self):
        return self.name

    def delete(self, *args, **kwargs):
        # Supprimer l'image lors de la suppression de l'entrée
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)