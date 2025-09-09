from .functions import _EnviarMail, RellenarPlantilla

def SendMail(ar_mails, casilla, plantilla, dict_plantilla = None, files = None, tabla=''):
    cuerpo = str(plantilla.cuerpo)
    if dict_plantilla != None:
        cuerpo = RellenarPlantilla(plantilla, dict_plantilla)
    cuerpo+= tabla
    
    _EnviarMail(
        ar_mails,
        plantilla.asunto,
        cuerpo,
        casilla.nombre,
        casilla.host,
        casilla.port,
        casilla.username,
        casilla.password,
        files)
