from ..models import Plantillas

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Plantillas.objects.filter(id=id).exists()