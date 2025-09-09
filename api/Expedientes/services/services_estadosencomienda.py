from ..models import EstadosEncomienda

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return EstadosEncomienda.objects.filter(id=id).exists()