from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from konta.models import User
from posty.models import Post
import os
class Command(BaseCommand):
    help='Tworzy konta demonstracyjne i posty. Wymaga DEMO_PASSWORD.'
    @transaction.atomic
    def handle(self,*args,**kwargs):
        password=os.environ.get('DEMO_PASSWORD','')
        if len(password)<10: raise CommandError('Ustaw DEMO_PASSWORD (minimum 10 znaków).')
        for name,role in [('demo_admin','ADMIN'),('demo_moderator','MODERATOR'),('demo_a','USER'),('demo_b','USER')]:
            u,created=User.objects.get_or_create(username=name,defaults={'email':name+'@example.invalid','rola':role})
            if created:
                u.set_password(password);u.save();Post.objects.create(autor=u,tresc='Przykładowy post '+name)
            self.stdout.write(name+(' utworzony' if created else ' już istnieje'))
