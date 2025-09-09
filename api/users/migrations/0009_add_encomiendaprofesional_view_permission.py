# Generated migration to add encomiendaprofesional_view permission
# Created: 2025-08-21

from django.db import migrations
from django.db.models import Q

def add_encomiendaprofesional_view_permission(apps, schema_editor):
    """
    Crea el permiso encomiendaprofesional_view si no existe y lo asigna al usuario hr
    """
    Permisos = apps.get_model('users', 'Permisos')
    User = apps.get_model('users', 'User')
    
    # Verificar si el permiso ya existe
    permiso = None
    try:
        permiso = Permisos.objects.get(nombre='encomiendaprofesional_view')
        print("El permiso encomiendaprofesional_view ya existe")
    except Permisos.DoesNotExist:
        # Buscar el permiso padre encomiendaprofesional
        padre = None
        try:
            padre = Permisos.objects.get(nombre='encomiendaprofesional')
            print("Encontrado permiso padre encomiendaprofesional")
        except Permisos.DoesNotExist:
            # Buscar el permiso abuelo expedientes
            abuelo = None
            try:
                abuelo = Permisos.objects.get(nombre='expedientes')
                print("Encontrado permiso abuelo expedientes")
            except Permisos.DoesNotExist:
                # Crear permiso abuelo expedientes
                abuelo = Permisos.objects.create(
                    nombre='expedientes',
                    descripcion='Expedientes',
                    padre=None
                )
                print("Creado permiso abuelo expedientes")
            
            # Crear permiso padre encomiendaprofesional
            padre = Permisos.objects.create(
                nombre='encomiendaprofesional',
                descripcion='Encomienda Profesional',
                padre=abuelo
            )
            print("Creado permiso padre encomiendaprofesional")
        
        # Crear permiso encomiendaprofesional_view
        permiso = Permisos.objects.create(
            nombre='encomiendaprofesional_view',
            descripcion='Ver Lista',
            padre=padre
        )
        print("Creado permiso encomiendaprofesional_view")
    
    # Asignar el permiso al usuario hr
    try:
        hr = User.objects.get(Q(username='hr') | Q(username='HR'))
        if not hr.permisos.filter(id=permiso.id).exists():
            hr.permisos.add(permiso)
            print(f"Permiso encomiendaprofesional_view asignado al usuario {hr.username}")
        else:
            print(f"El usuario {hr.username} ya tiene el permiso encomiendaprofesional_view")
    except User.DoesNotExist:
        print("No se encontró el usuario hr")

def remove_encomiendaprofesional_view_permission(apps, schema_editor):
    """
    No hacemos nada en el rollback para preservar la integridad de los datos
    """
    pass

class Migration(migrations.Migration):
    
    dependencies = [
        ('users', '0008_add_visaciones_permissions'),
    ]
    
    operations = [
        migrations.RunPython(
            add_encomiendaprofesional_view_permission,
            remove_encomiendaprofesional_view_permission
        ),
    ]
