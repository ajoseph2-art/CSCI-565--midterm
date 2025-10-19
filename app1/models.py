from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Board(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    location = models.CharField(max_length=2)  # e.g., "a1", "b2"
    piece = models.CharField(max_length=10)    # Unicode character for chess piece
    class Meta:
        unique_together = ("user", "location")
