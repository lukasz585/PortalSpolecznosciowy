import uuid
from django.db import models
from django.conf import settings
from django.db.models import Q
class RozmowaQuerySet(models.QuerySet):
    def widoczne_dla(self,user): return self.filter(Q(osoba1=user)|Q(osoba2=user))
class Rozmowa(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    osoba1=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='rozmowy1')
    osoba2=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='rozmowy2')
    objects=RozmowaQuerySet.as_manager()
    class Meta:
        constraints=[models.UniqueConstraint(fields=['osoba1','osoba2'],name='unikalna_rozmowa'),models.CheckConstraint(condition=Q(osoba1__lt=models.F('osoba2')),name='kolejnosc_rozmowy')]
class Wiadomosc(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    rozmowa=models.ForeignKey(Rozmowa,on_delete=models.CASCADE,related_name='wiadomosci')
    nadawca=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    tresc=models.TextField(max_length=5000)
    dodano=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['dodano','id']
