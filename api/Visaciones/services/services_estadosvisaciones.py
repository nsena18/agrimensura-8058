from ..models import VisacionesEstadosPlantillas

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return VisacionesEstadosPlantillas.objects.filter(id=id).exists()