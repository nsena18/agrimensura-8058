from django.db import models
from django.contrib.auth.models import User
from Comitentes.models import Comitentes
from django.utils import timezone

from Expedientes.models import EncomiendaProfesional

class Notas(models.Model):
	descripcion = models.TextField()
	fecha = models.DateTimeField(null=True, blank=True, default=timezone.now)
    
	autor = models.ForeignKey(User, on_delete=models.CASCADE)

	destinatario = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='nota_destinatario')
	encomiendaProfesional = models.ForeignKey(EncomiendaProfesional, null=True, blank=True, on_delete=models.CASCADE, related_name='nota_ep')
	

class TipoEventos(models.Model):
	nombre = models.CharField(max_length=100)
	backgroundColor = models.CharField(max_length=6)
	color = models.CharField(max_length=6)
	# habilitado = models.BooleanField(default=True)
	debaja = models.BooleanField(default=False)

	def delete(self, *args, **kwargs):
		try:
			super(TipoEventos, self).delete(*args, **kwargs)
		except Exception as ex:
			self.debaja = True
			self.save()
	
	def clean(self, *args, **kwargs):
		_errors = {}
		base_query = TipoEventos.objects.filter(debaja=False)
		if self.id != None:
			base_query = base_query.exclude(id=self.id)
		if base_query.filter(nombre=self.nombre).exists():
			_errors['nombre'] = [ErrorDetail('Ya existe un registro con este nombre.','unique'),]
		if _errors != {}:
			raise ValidationError(_errors)
		super(TipoEventos, self).clean(*args, **kwargs)


class EventosCalendar(models.Model):
	TipoVisibilidad = (
        (1, 'Usuario'),
        (2, 'Todos'),
    )

	nombre = models.CharField(max_length=150)
	tipoEvento = models.ForeignKey(TipoEventos, on_delete=models.PROTECT)

	comienzo = models.DateTimeField()
	fin = models.DateTimeField()
	descripcion = models.TextField(null=True, blank=True)
	visible = models.IntegerField(
        choices=TipoVisibilidad,
        default=1,
        blank=False,
        null=False,
    )
	# usuario = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
	usuario = models.ManyToManyField(User, related_name='usuarios', blank=True)

	comitentes = models.ManyToManyField(Comitentes, related_name='comitentes', blank=True)

	encomiendaProfesional = models.ForeignKey(EncomiendaProfesional, null=True, blank=True, on_delete=models.CASCADE, related_name='eventos_calendar_ep')
	
	autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="eventos_creados")
	debaja = models.BooleanField(default=False)