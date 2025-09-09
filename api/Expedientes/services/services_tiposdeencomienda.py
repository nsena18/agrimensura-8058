from ..models import TiposDeEncomienda

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return TiposDeEncomienda.objects.filter(id=id).exists()