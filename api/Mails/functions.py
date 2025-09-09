import json
import math
import os

import pystache
from django.core.mail import EmailMessage, get_connection


def _EnviarMail(emails, asunto, contenido, fromname, host, port, username, password, files=None):
    print(f"=== INICIANDO ENVÍO DE CORREO ===")
    print(f"Destinatarios: {emails}")
    print(f"Asunto: {asunto}")
    print(f"De: {fromname}")
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Username: {username}")
    print(f"Password: {'***' if password else 'No configurado'}")
    print(f"Archivos: {files}")

    try:
        print("Creando conexión...")
        connection = get_connection(host=host, port=port, username=username, password=password, use_tls=False)
        print(f"Conexión creada: {connection}")

        print("Creando mensaje de email...")
        email = EmailMessage(subject=asunto, body=contenido, from_email=fromname, to=emails, connection=connection)
        print(f"Email creado: {email}")

        email.content_subtype = "html"

        if((files!=None) & (files!='')):
            print(f"Adjuntando archivo: {files}")
            email.attach_file(files)

        print("Enviando email...")
        result = email.send()
        print(f"Resultado del envío: {result}")
        print("=== CORREO ENVIADO EXITOSAMENTE ===")

        return result

    except Exception as e:
        print(f"=== ERROR AL ENVIAR CORREO ===")
        print(f"Error: {e}")
        import traceback
        print(f"Traceback completo: {traceback.format_exc()}")
        print("=== FIN ERROR ===")
        return False

# plantilla: objeto
# objeto: dict
def RellenarPlantilla(obj_plantilla, dict_objeto):
    return pystache.render(obj_plantilla.cuerpo, dict_objeto)

"""
Documentación de pystache

{
  "stooges": [
    { "name": "Moe" },
    { "name": "Larry" },
    { "name": "Curly" }
  ]
}

+

"{{#stooges}}
<b>{{name}}</b>
{{/stooges}}"

=

<b>Moe</b>
<b>Larry</b>
<b>Curly</b>

----

{
  "musketeers": ["Athos", "Aramis", "Porthos", "D'Artagnan"]
}

+

{{#musketeers}}
* {{.}}
{{/musketeers}}

=

* Athos
* Aramis
* Porthos
* D'Artagnan

"""
