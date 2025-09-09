from ..models import Categorias

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return Categorias.objects.filter(id=id).exists()