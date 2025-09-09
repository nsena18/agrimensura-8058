from ..models import VisacionEncomienda

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return VisacionEncomienda.objects.filter(id=id).exists()

