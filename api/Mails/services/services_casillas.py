from ..models import Casillas

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Casillas.objects.filter(id=id).exists()