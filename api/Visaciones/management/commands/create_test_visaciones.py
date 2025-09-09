from django.core.management.base import BaseCommand
from Visaciones.models import VisacionesEstadosPlantillas, ControlEstado, VisacionEncomienda
from Expedientes.models import EncomiendaProfesional
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Crea datos de prueba para Visaciones'
    
    def handle(self, *args, **options):
        # 1. Verificar si hay encomiendas profesionales
        encomiendas_count = EncomiendaProfesional.objects.count()
        self.stdout.write(f"Encomiendas disponibles: {encomiendas_count}")
        
        if encomiendas_count == 0:
            self.stdout.write(self.style.ERROR("No hay encomiendas profesionales disponibles"))
            return
        
        # 2. Verificar/crear estados de control
        estados_count = ControlEstado.objects.count()
        self.stdout.write(f"Estados de control existentes: {estados_count}")
        
        estado = None
        if estados_count == 0:
            estado = ControlEstado.objects.create(
                nombre='Previa', 
                numero=1, 
                es_ultimo=False, 
                color_texto='FFFFFF', 
                color_fondo='5CB85C'
            )
            self.stdout.write(self.style.SUCCESS(f"Estado de control creado: {estado}"))
        else:
            estado = ControlEstado.objects.first()
            self.stdout.write(f"Usando estado existente: {estado}")
        
        # 3. Verificar/crear plantillas de visación
        plantillas_count = VisacionesEstadosPlantillas.objects.count()
        self.stdout.write(f"Plantillas existentes: {plantillas_count}")
        
        plantilla = None
        if plantillas_count == 0:
            plantilla = VisacionesEstadosPlantillas.objects.create(
                numero=1, 
                nombre='Plantilla Prueba', 
                background='5CB85C', 
                texto='FFFFFF',
                archivoobligatorio=False, 
                labelarchivo='Archivo', 
                titulomodal='Visación de prueba', 
                avanzacliente=False, 
                activemail=False,
                diasestimados=30,
                diascaducidad=365
            )
            self.stdout.write(self.style.SUCCESS(f"Plantilla creada: {plantilla}"))
        else:
            plantilla = VisacionesEstadosPlantillas.objects.first()
            self.stdout.write(f"Usando plantilla existente: {plantilla}")
        
        # 4. Verificar visaciones existentes
        visaciones_count = VisacionEncomienda.objects.count()
        self.stdout.write(f"Visaciones existentes: {visaciones_count}")
        
        # 5. Crear visaciones de prueba
        encomiendas = EncomiendaProfesional.objects.all()[:5]  # Usar hasta 5 encomiendas
        
        for i, encomienda in enumerate(encomiendas):
            try:
                # Comprobar si ya existe una visación para esta encomienda
                if VisacionEncomienda.objects.filter(encomiendaprofesional=encomienda).exists():
                    self.stdout.write(f"Ya existe una visación para la encomienda {encomienda.nroOrden}")
                    continue
                
                visacion = VisacionEncomienda.objects.create(
                    encomiendaprofesional=encomienda,
                    estadosplantillas=plantilla,
                    controlestados=estado,
                    nro_expediente=f'TEST-{i+1:03d}',
                    fechaestimacion=date.today() + timedelta(days=30),
                    fechacaducidad=date.today() + timedelta(days=365)
                )
                self.stdout.write(self.style.SUCCESS(
                    f"Visación creada: ID={visacion.id}, Encomienda={encomienda.nroOrden}"
                ))
            except Exception as e:
                self.stdout.write(self.style.ERROR(
                    f"Error al crear visación para encomienda {encomienda.id}: {str(e)}"
                ))
        
        # 6. Verificar resultado final
        visaciones_final = VisacionEncomienda.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f"Proceso completado. Ahora hay {visaciones_final} visaciones en la base de datos."
        ))
