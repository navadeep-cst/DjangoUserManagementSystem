from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description= models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.updated_at:
            return f"{self.title}\n{self.description}\n{self.created_at}\n{self.updated_at}"
        return f"{self.title}\n{self.description}\n{self.created_at}"