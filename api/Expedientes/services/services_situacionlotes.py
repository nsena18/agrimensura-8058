from ..models import SituacionLotes

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return SituacionLotes.objects.filter(id=id).exists()