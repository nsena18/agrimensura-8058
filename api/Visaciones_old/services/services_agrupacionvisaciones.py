from ..models import AgrupacionVisaciones

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return AgrupacionVisaciones.objects.filter(id=id).exists()