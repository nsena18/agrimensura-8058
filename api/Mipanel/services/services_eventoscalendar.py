from ..models import EventosCalendar

def Exists(id):
    """
    Devuelve True o Falso de acuerdo a si existe o no.
    """
    return EventosCalendar.objects.filter(id=id).exists()