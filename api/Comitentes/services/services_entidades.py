from ..models import Entidades

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Entidades.objects.filter(id=id).exists()