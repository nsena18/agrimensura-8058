from django.db import models

class Casillas(models.Model):
    nombre = models.CharField(max_length=50, blank=False,null=False)
    host = models.CharField(max_length=100, blank=False,null=False)
    username = models.CharField(max_length=100, blank=False,null=False)
    password = models.CharField(max_length=100, blank=False,null=False)
    port = models.IntegerField(blank=False,null=False)
    debaja = models.BooleanField(default=False)

    def __str__(self):
        return self.nombre

class Plantillas(models.Model):
    descripcion = models.CharField(max_length=255, blank=False,null=False)
    cuerpo = models.TextField(blank=False,null=False)
    asunto = models.CharField(max_length=100, blank=False,null=False)
    debaja = models.BooleanField(default=False)

    def __str__(self):
        return self.descripcion

class ConfiguracionMail(models.Model):
    casilla = models.ForeignKey(Casillas, null=True, blank=True, on_delete=models.PROTECT)

    plantillaRegistroUsuario = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaregistrousuario')
    activeRegistroUsuario = models.BooleanField(default=False)

    # RUA = Registro Usuarios Mail a Administrador
    plantillaRUA = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillarua')
    activeRUA = models.BooleanField(default=False)
    emailRUA = models.CharField(max_length=150, default='')

    plantillaForgottenPass = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaforgottenpass')
    activeForgottenPass = models.BooleanField(default=False)

    # EPF = Encomienda Profesional Finalizado
    plantillaEPF = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaepf')
    activeEPF = models.BooleanField(default=False)

    # EPP = Encomienda Profesional Presupuesto
    plantillaEPP = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaepp')
    activeEPP = models.BooleanField(default=False)

    # EPCE = Encomienda Profesional Cambio Estado
    plantillaEPCE = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaepce')
    activeEPCE = models.BooleanField(default=False)

    # CC = Confirmacion Comitente
    plantillaCC = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillacc')
    activeCC = models.BooleanField(default=False)

    # CE = Creación Evento
    plantillaCE = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillace')
    activeCE= models.BooleanField(default=False)

    # CN = Creación Nota
    plantillaCN = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillacn')
    activeCN= models.BooleanField(default=False)

    # AE = Aviso Evento
    plantillaAE = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaae')
    activeAE= models.BooleanField(default=False)
    diasPreviosAE = models.IntegerField(default=1)

    # ECE = Edicion de cliente encomienda
    plantillaECE = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillaece')
    activeECE= models.BooleanField(default=False)

    # CUA = Creacion de Usuario Administrativo
    plantillaCUA = models.ForeignKey(Plantillas, null=True, blank=True, on_delete=models.PROTECT, related_name='plantillacua')
    activeCUA = models.BooleanField(default=False)