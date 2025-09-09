from ..models import VisacionPrecargada

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return VisacionPrecargada.objects.filter(id=id).exists()