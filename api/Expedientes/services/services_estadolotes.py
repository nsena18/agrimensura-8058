from ..models import EstadoLotes

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return EstadoLotes.objects.filter(id=id).exists()