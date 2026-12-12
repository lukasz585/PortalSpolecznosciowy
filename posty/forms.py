from django import forms
from .models import Post,Komentarz
class PostForm(forms.ModelForm):
    class Meta:
        model=Post
        fields=['tresc','zdjecie','widocznosc']
        widgets={'zdjecie':forms.FileInput()}
    def clean_zdjecie(self):
        f=self.cleaned_data.get('zdjecie')
        if f and hasattr(f,'image') and (f.size>5*1024*1024 or f.image.format not in ('JPEG','PNG','WEBP')):
            raise forms.ValidationError('Dozwolone JPG, PNG, WebP do 5 MB.')
        return f
class KomentarzForm(forms.ModelForm):
    class Meta:
        model=Komentarz
        fields=['tresc']
