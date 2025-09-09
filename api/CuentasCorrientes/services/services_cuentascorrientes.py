from ..models import CuentasCorrientes

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return CuentasCorrientes.objects.filter(id=id).exists()