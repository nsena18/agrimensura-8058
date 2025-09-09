from ..models import TipoEventos

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return TipoEventos.objects.filter(id=id).exists()