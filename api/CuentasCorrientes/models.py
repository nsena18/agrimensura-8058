from django.db import models
from Comitentes.models import Comitentes
from Expedientes.models import EncomiendaProfesional
from django.utils import timezone

# Medios de pagos
class MediosDePago(models.Model):
    nombre = models.CharField(max_length=100)

# Movimientos de ctacte sobre los comitentes
class CuentasCorrientes(models.Model):
    Tipos = (
        (0, 'INGRESO'),
        (1, 'EGRESO'),
    )

    fecha = models.DateTimeField(default=timezone.now)
    comitente = models.ForeignKey(Comitentes, blank=False, null=False, on_delete=models.CASCADE)
    encomiendaProfesional = models.ForeignKey(EncomiendaProfesional, blank=True, null=True, on_delete=models.CASCADE,  related_name='cuentacorriente_encomienda')
    detalle = models.CharField(max_length=1024, blank=True, null=True)
    importe = models.FloatField()
    medioDePago = models.ForeignKey(MediosDePago, blank=True, null=True, on_delete=models.PROTECT)
    tipo = models.IntegerField(
                        choices=Tipos,
                        default=0,
                        blank=False,
                        null=False,
                    )

# Ingresos relacionados a una encomienda
class AplicacionesEncomienda(models.Model):
    fecha = models.DateTimeField(default=timezone.now)
    encomiendaProfesional = models.ForeignKey(EncomiendaProfesional, blank=True, null=True, on_delete=models.CASCADE, related_name='aplicaciones_encomienda')
    importe = models.FloatField()