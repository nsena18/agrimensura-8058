from django.db import models
from Geograficas.models import Localidades, Provincias
from django.contrib.auth.models import User

class Categorias(models.Model):
    nombre = models.CharField(max_length=100) 
    debaja = models.BooleanField(default=False)

class Profesiones(models.Model):
    nombre = models.CharField(max_length=100) 
    debaja = models.BooleanField(default=False)

class TiposEntidades(models.Model):
    nombre = models.CharField(max_length=100) 
    debaja = models.BooleanField(default=False)


class Entidades(models.Model):
    nombre = models.CharField(max_length=100) 
    debaja = models.BooleanField(default=False)
    telefono = models.CharField(null=True, blank=True, max_length=50)
    direccion = models.CharField(null=True, blank=True, max_length=100)
    email = models.CharField(null=True, blank=True, max_length=150)
    tipoEntidad = models.ForeignKey(TiposEntidades, on_delete=models.PROTECT)

class Comitentes(models.Model):
    TiposIva = (
        (0, 'Sin Iva'),
        (1, 'Resp Inscripto'),
        (2, 'Monotributo'),
        (3, 'Exento'),
        (4, 'Consumidor Final'),
    )
    
    TiposComitente = (
        ('comitente', 'Comitente'),
        ('gestor', 'Gestor'),
    )

    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100) 
    apellido = models.CharField(max_length=100)
    documento = models.CharField(null=True, blank=True, max_length=25) 
    telefono = models.CharField(null=True, blank=True, max_length=50)
    telefono2 = models.CharField(null=True, blank=True, max_length=50)
    telefono3 = models.CharField(null=True, blank=True, max_length=50)
    direccion = models.CharField(null=True, blank=True, max_length=100) 

    provincia = models.ForeignKey(Provincias, null=True, blank=True, on_delete=models.PROTECT)
    localidad = models.ForeignKey(Localidades, null=True, blank=True, on_delete=models.PROTECT)
    categoria = models.ForeignKey(Categorias, null=True, blank=True, on_delete=models.PROTECT)
    profesion = models.ForeignKey(Profesiones, null=True, blank=True, on_delete=models.PROTECT)

    email = models.CharField(null=True, blank=True, max_length=100)
    observaciones = models.TextField(null=True, blank=True)
    responsableIva = models.IntegerField(
                        choices=TiposIva,
                        default=0,
                        blank=False,
                        null=False,
                    )
    entidad = models.ForeignKey(Entidades, null=True, blank=True, on_delete=models.SET_NULL)

    confirmacion = models.BooleanField(default=False)
    debaja = models.BooleanField(default=False)
    
    # Campo para diferenciar entre Comitente y Gestor
    tipo = models.CharField(
        max_length=20,
        choices=TiposComitente,
        default='comitente',
        verbose_name='Tipo',
        help_text='Tipo de registro: Comitente o Gestor'
    )


