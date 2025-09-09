from ..models import ConfiguracionMail

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return ConfiguracionMail.objects.filter(id=id).exists()
