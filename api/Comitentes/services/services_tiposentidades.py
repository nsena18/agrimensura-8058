from ..models import TiposEntidades

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return TiposEntidades.objects.filter(id=id).exists()