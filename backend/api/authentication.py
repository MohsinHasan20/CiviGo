import firebase_admin
from firebase_admin import credentials, auth
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import User
from django.conf import settings

# Initialize Firebase Admin SDK
# If credentials are not provided, it falls back to application default credentials
# Alternatively, you can pass a path to a service account JSON key using settings.FIREBASE_CREDENTIALS
if not firebase_admin._apps:
    try:
        if hasattr(settings, 'FIREBASE_CREDENTIALS') and settings.FIREBASE_CREDENTIALS:
            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS)
            firebase_admin.initialize_app(cred)
        else:
            firebase_admin.initialize_app()
    except Exception as e:
        print(f"Warning: Failed to initialize Firebase Admin: {e}")

class FirebaseAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        id_token = auth_header.split(' ').pop()

        try:
            decoded_token = auth.verify_id_token(id_token)
        except Exception as e:
            raise AuthenticationFailed(f'Invalid Firebase ID Token: {e}')

        email = decoded_token.get('email')
        if not email:
            raise AuthenticationFailed('Firebase token does not contain an email.')

        try:
            user = User.objects.get(email=email)
            if not user.active:
                raise AuthenticationFailed('User is inactive.')
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found in the local database.')

        return (user, decoded_token)
