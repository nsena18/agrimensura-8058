from users.models import Perfil, User

from .models import Comitentes


def is_email_available(data):
    if(data['email']!='' and
        ((User.objects.filter(email=data['email']).count()>0)
        or
        (Comitentes.objects.filter(email=data['email']).count()>0))):
        return False
    else:
        return True
