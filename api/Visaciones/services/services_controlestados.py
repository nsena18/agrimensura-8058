from ..models import ControlEstado

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return ControlEstado.objects.filter(id=id).exists()

