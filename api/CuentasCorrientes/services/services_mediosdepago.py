from ..models import MediosDePago

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return MediosDePago.objects.filter(id=id).exists()