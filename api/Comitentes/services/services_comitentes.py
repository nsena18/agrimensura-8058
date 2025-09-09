from ..models import Comitentes

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Comitentes.objects.filter(id=id).exists()