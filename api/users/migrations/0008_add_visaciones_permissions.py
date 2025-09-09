# Generated migration to add Visaciones permissions
# Created: 2025-08-21

from django.db import migrations

def create_visaciones_permissions(apps, schema_editor):
    """
    Crea los permisos de visaciones siguiendo el patrón jerárquico existente
    """
    Permisos = apps.get_model('users', 'Permisos')
    
    # 1. Crear permiso padre "visaciones" (equivalente a "expedientes")
    visaciones_padre = Permisos.objects.create(
        nombre="visaciones",
        descripcion="Visaciones",
        padre=None
    )
    
    # 2. Crear permiso hijo "visaciones_encomienda" (equivalente a "encomiendaprofesional")
    visaciones_encomienda = Permisos.objects.create(
        nombre="visaciones_encomienda",
        descripcion="Visaciones Encomienda",
        padre=visaciones_padre
    )
    
    # 3. Crear permisos específicos de acciones
    permisos_acciones = [
        ("visaciones_view", "Ver Lista"),
        ("visaciones_new", "Agregar"),
        ("visaciones_edit", "Editar"), 
        ("visaciones_detail", "Ver"),
        ("visaciones_delete", "Eliminar")
    ]
    
    for nombre, descripcion in permisos_acciones:
        Permisos.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            padre=visaciones_encomienda
        )

def remove_visaciones_permissions(apps, schema_editor):
    """
    Rollback: elimina todos los permisos de visaciones
    """
    Permisos = apps.get_model('users', 'Permisos')
    
    # Eliminar todos los permisos relacionados con visaciones
    Permisos.objects.filter(nombre__startswith='visaciones').delete()

class Migration(migrations.Migration):
    
    dependencies = [
        ('users', '0007_perfil_forgottenpass'),
    ]
    
    operations = [
        migrations.RunPython(
            create_visaciones_permissions,
            remove_visaciones_permissions
        ),
    ]
