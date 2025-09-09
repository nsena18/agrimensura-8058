from ..models import Profesiones

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Profesiones.objects.filter(id=id).exists()