from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.core.exceptions import PermissionDenied
from .models import Usuario

class CustomSocialAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):
        email = sociallogin.user.email

        if not (
            email.endswith("@unprg.edu.pe") or
            email.endswith("@gmail.com")
        ):
            raise PermissionDenied("Correo no autorizado")

        Usuario.objects.get_or_create(
            email=email,
            defaults={
                "nombre": sociallogin.user.get_full_name(),
                "rol": "ESTUDIANTE"
            }
        )
