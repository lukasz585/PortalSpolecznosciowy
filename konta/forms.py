from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RejestracjaForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        label="Adres e-mail"
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

        labels = {
            'username': 'Login',
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                "Konto z tym adresem e-mail już istnieje."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        # Każda rejestracja otrzymuje zwykłą rolę.
        user.rola = User.Role.USER
        user.zablokowany = False

        if commit:
            user.save()

        return user


class ProfilForm(forms.ModelForm):
    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'image'):
            if avatar.size > 5 * 1024 * 1024 or avatar.image.format not in ('JPEG', 'PNG', 'WEBP'):
                raise forms.ValidationError('Dozwolone są JPG, PNG i WebP do 5 MB.')
        return avatar


    class Meta:
        model = User
        fields = [
            'avatar',
            'opis',
            'miasto',
            'data_urodzenia',
            'prywatnosc',
        ]

        labels = {
            'avatar': 'Zdjęcie profilowe',
            'opis': 'O mnie',
            'miasto': 'Miasto',
            'data_urodzenia': 'Data urodzenia',
            'prywatnosc': 'Prywatność profilu',
        }

        widgets = {
            'opis': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Napisz kilka słów o sobie...'
            }),
            'data_urodzenia': forms.DateInput(attrs={
                'type': 'date'
            }),
        }
