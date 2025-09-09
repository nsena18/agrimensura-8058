from ..models import ObjetosDeTrabajo

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return ObjetosDeTrabajo.objects.filter(id=id).exists()