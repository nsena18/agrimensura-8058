from ..models import Notas

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Notas.objects.filter(id=id).exists()