from ..models import Provincias

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Provincias.objects.filter(id=id).exists()