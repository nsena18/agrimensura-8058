from django.db import models
	
class Provincias(models.Model):	
	nombre = models.CharField(max_length=50)
	debaja = models.BooleanField(default=False)

	def delete(self, *args, **kwargs):
		try:
			super(Provincias, self).delete(*args, **kwargs)
		except Exception as ex:
			self.debaja = True
			self.save()
	
	def clean(self, *args, **kwargs):
		"""
		Estas validaciones de unique hay que hacerlas acá porque es acá donde convergen los ID con los demás parámetros.
		"""
		_errors = {}
		base_query = Provincias.objects.filter(debaja=False)
		if self.id != None:
			base_query = base_query.exclude(id=self.id)
		if base_query.filter(nombre=self.nombre).exists():
			_errors['nombre'] = [ErrorDetail('Ya existe un registro con este nombre.','unique'),]
		if _errors != {}:
			raise ValidationError(_errors)
		super(Provincias, self).clean(*args, **kwargs)
	
class Localidades(models.Model):	
	nombre = models.CharField(max_length=100)
	codigoPostal = models.CharField(max_length=10)
	provincia = models.ForeignKey(Provincias, on_delete=models.PROTECT)
	debaja = models.BooleanField(default=False)

	def delete(self, *args, **kwargs):
		try:
			super(Localidades, self).delete(*args, **kwargs)
		except Exception as ex:
			self.debaja = True
			self.save()

	def clean(self, *args, **kwargs):
		"""
		Estas validaciones de unique hay que hacerlas acá porque es acá donde convergen los ID con los demás parámetros.
		"""
		_errors = {}
		base_query = Localidades.objects.filter(debaja=False)
		if self.id != None:
			base_query = base_query.exclude(id=self.id)
		if base_query.filter(nombre=self.nombre).filter(provincia_id=self.provincia_id).exists():
			_errors['nombre'] = [ErrorDetail('Ya existe un registro con este nombre.','unique'),]
		if _errors != {}:
			raise ValidationError(_errors)
		super(Localidades, self).clean(*args, **kwargs)