from ..models import Localidades

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Localidades.objects.filter(id=id).exists()