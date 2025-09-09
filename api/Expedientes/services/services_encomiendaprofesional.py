from ..models import EncomiendaProfesional

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return EncomiendaProfesional.objects.filter(id=id).exists()