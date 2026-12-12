import uuid
from django.db import models
from django.conf import settings
from posty.models import Post,Komentarz
class Zgloszenie(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    zglaszajacy=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='+')
    autor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='+')
    post=models.ForeignKey(Post,null=True,blank=True,on_delete=models.SET_NULL)
    komentarz=models.ForeignKey(Komentarz,null=True,blank=True,on_delete=models.SET_NULL)
    rodzaj=models.CharField(max_length=20)
    powod=models.TextField(max_length=1000)
    status=models.CharField(max_length=20,default='NOWE')
    dodano=models.DateTimeField(auto_now_add=True)
class Dzialanie(models.Model):
    zgloszenie=models.ForeignKey(Zgloszenie,on_delete=models.CASCADE)
    moderator=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    akcja=models.CharField(max_length=20)
    dodano=models.DateTimeField(auto_now_add=True)
