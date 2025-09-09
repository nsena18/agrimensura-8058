from django.core.exceptions import ObjectDoesNotExist, FieldDoesNotExist

from paradigma.objects.classes import DataTransferResultSet

from ..services.services_cuentascorrientes import Exists
from ..serializers import CuentasCorrientesSerializer
from ..models import CuentasCorrientes, AplicacionesEncomienda

from Expedientes.services.services_encomiendaprofesional import Exists as ExistsEncomienda
from Comitentes.services.services_comitentes import Exists as ExistsComitente

from django.db.models import F, Value, Sum, Case, When, FloatField
from django.db.models.functions import Concat, Coalesce
from django.db import transaction

# Devuelve los movimientos ordenados por fecha ascendente, separa los importes en ingresos y egresos 
# segun el tipo y agrega "subtotal" como campo sumarizador.
def List(dto_drml):
    db_query = CuentasCorrientes.objects.annotate(
        ingreso = Case(
            When(tipo=0, then=F('importe')),
            default=0,
            output_field=FloatField()
        ),
        egreso = Case(
            When(tipo=1, then=F('importe')),
            default=0,
            output_field=FloatField()
        ),
    ).order_by('fecha')
    db_query = dto_drml.FilterList(db_query)
    db_query = dto_drml.LimitList(db_query)
    
    serialized = CuentasCorrientesSerializer(db_query, many=True, fields=(dto_drml.fields), depth=(dto_drml.depth))

    # Agrego el sumarizador de subtotal (sumo los ingresos y resto los egresos)
    list_data = []
    if(len(list(serialized.data))>0):
        saldo_i = 0
        saldo_e = 0
        for data in list(serialized.data):
            saldo_i += data['ingreso']
            saldo_e += data['egreso']
            data['subtotal'] = (saldo_i - saldo_e)
            list_data.append(data)

    return DataTransferResultSet(list_data, db_query.count(), db_query.count(), dto_drml.page, dto_drml.pageSize)

def Get(id, fields = [], depth = None):
    if Exists(id):
        obj = CuentasCorrientes.objects.get(id=id)
        serializer = CuentasCorrientesSerializer(obj, fields=(fields), depth=(depth))
        return serializer.data
    else:
        raise ObjectDoesNotExist(id)
    
def Create(data, data_user):
    obj = CuentasCorrientes(**data)
    obj.full_clean()
    obj.save()
    return Get(obj.id)

def Edit(id, data):
    if Exists(id):
        obj = CuentasCorrientes.objects.get(id=id)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.full_clean()
        obj.save()
        return Get(obj.id)
    else:
        raise ObjectDoesNotExist(id)

def Delete(id):
    if Exists(id):
        CuentasCorrientes.objects.get(id=id).delete()
    else:
        raise ObjectDoesNotExist(id)

# Obtiene el estado de deuda de una encomienda, si no existe devuelve data = False
def GetEstadoDeuda(id):
    if ExistsEncomienda(id):
        if(CuentasCorrientes.objects.filter(encomiendaProfesional_id=id, tipo=1).count()>0):
            obj_deuda = CuentasCorrientes.objects.filter(encomiendaProfesional_id=id, tipo=1).first()
            return Get(obj_deuda.id)
        else:
            return {'data': False}
    else:
        raise ObjectDoesNotExist(id)

# Edita el Estado de Deuda de una encomienda (solo puede haber un movimiento de egreso relacionado a una encomienda si ya existe lo reemplaza sino lo crea)
def EstadoDeuda(id, data):
    if ExistsEncomienda(id):
        if(CuentasCorrientes.objects.filter(encomiendaProfesional_id=id, tipo=1).count()>0):
            obj_deuda = CuentasCorrientes.objects.filter(encomiendaProfesional_id=id, tipo=1).first()
            obj_deuda.importe = data['importe']
            obj_deuda.fecha = data['fecha']
            obj_deuda.detalle = data['detalle']
            obj_deuda.save()
        else:
            obj = CuentasCorrientes(**data)
            obj.tipo = 1
            obj.encomiendaProfesional_id = id
            obj.full_clean()
            obj.save()
    else:
        raise ObjectDoesNotExist(id)

# Genera un cobro y aplicaciones. Si el importe del cobro es 0 no se generara el mismo y solo se generara la aplicacion si se recibe aplicacionesEncomienda.
def CobroAplicacion(id, data, aplicacionesEncomienda):
    if ExistsComitente(id):
        with transaction.atomic():
            if(data['importe']>0):
                obj = CuentasCorrientes(**data)
                obj.tipo = 0
                obj.encomiendaProfesional_id = None
                obj.full_clean()
                obj.save()

            if (aplicacionesEncomienda!=None):
                for ae in aplicacionesEncomienda:
                    new_aplicacion = AplicacionesEncomienda()
                    new_aplicacion.id = None
                    new_aplicacion.encomiendaProfesional_id = ae['encomiendaProfesional_id']
                    new_aplicacion.importe = ae['importe']
                    new_aplicacion.save()
    else:
        raise ObjectDoesNotExist(id)

# Devuelve las encomiendas que poseen estado de deuda pendiente con su deuda correspondiente y el saldo a favor en la cta cte de un comitente dado.
def AplicacionesComitente(id):
    if ExistsComitente(id):
        if(CuentasCorrientes.objects.filter(comitente_id=id, tipo=1).count()>0):
            deudas = CuentasCorrientes.objects.filter(comitente_id=id, tipo=1)
            serializedDeuda = CuentasCorrientesSerializer(deudas, many=True, fields=([]), depth=(None))
            encomiendas = []
            for e in serializedDeuda.data:
                encomienda_id = e['encomiendaProfesional']['id']
                totalAplicadoxEnc = AplicacionesEncomienda.objects.filter(encomiendaProfesional_id=encomienda_id).aggregate(total = Coalesce(Sum('importe'), 0))['total']
                encomiendaProfesional = e['encomiendaProfesional']
                e['encomiendaProfesional'] = None
                encomiendas.append({'encomiendaProfesional': encomiendaProfesional, 'estadoDeuda': e, 'totalAplicado': totalAplicadoxEnc})

            totalAplicado = AplicacionesEncomienda.objects.filter(encomiendaProfesional__comitente_id=id).aggregate(total = Coalesce(Sum('importe'), 0))['total']
            totalIngresos = CuentasCorrientes.objects.filter(comitente_id=id, tipo=0).aggregate(total = Coalesce(Sum('importe'), 0))['total']
            
            return {'encomiendas': encomiendas, 'saldoCtaCte': (totalIngresos-totalAplicado)}
        else:
            return {'encomiendas': [], 'saldoCtaCte': 0}
    else:
        raise ObjectDoesNotExist(id)
    

# Total de importes aplicado y total ingresos en ctacte
def TotalAplicacionesEIngresos(id):
    if ExistsComitente(id):
        totalIngresos = CuentasCorrientes.objects.filter(comitente_id=id, tipo=0).aggregate(total = Coalesce(Sum('importe'), 0))['total']
        totalAplicado = AplicacionesEncomienda.objects.filter(encomiendaProfesional__comitente_id=id).aggregate(total = Coalesce(Sum('importe'), 0))['total'] 
        return {'totalAplicado': totalAplicado, 'totalIngresos': totalIngresos, 'saldoRestante': (totalIngresos-totalAplicado)}
    else:
        raise ObjectDoesNotExist(id)

# Devuelve el ultimo cobro realizado a un comitente dado
def CapturarUltimoCobro(comitente_id):
    if (CuentasCorrientes.objects.filter(tipo=0, comitente_id=comitente_id).count()>0):
        obj = CuentasCorrientes.objects.filter(tipo=0, comitente_id=comitente_id).order_by('-fecha').first()
        serializer = CuentasCorrientesSerializer(obj, fields=([]), depth=(None))
        return serializer.data
    else:
        raise ObjectDoesNotExist(comitente_id)

# Elimina el ultimo cobro realizado junto con las ultimas aplicaciones dependiendo si el 
# saldo de importes en ctacte es mayor a las aplicaciones realizadas por el comitente
def EliminarUltimoCobro(comitente_id):
    if (CuentasCorrientes.objects.filter(tipo=0, comitente_id=comitente_id).count()>0):
        # Capturo el movimiento a eliminar (ultimo movimiento de ingreso realizado)
        obj = CuentasCorrientes.objects.filter(tipo=0, comitente_id=comitente_id).order_by('-fecha').first()
        # Capturo la suma de los movimientos de ingresos y le resto el importe del movimiento a eliminar
        sumIngresos = CuentasCorrientes.objects.filter(tipo=0, comitente_id=comitente_id).aggregate(total=Sum(F('importe')))
        subtotalMovimientos=(sumIngresos['total']-obj.importe)
        # Capturo la suma de aplicaciones para determinar si se debe eliminar alguna
        sumAplicaciones = AplicacionesEncomienda.objects.filter(encomiendaProfesional__comitente_id=comitente_id).aggregate(total=Sum(F('importe')))
        subtotalAplicaciones = sumAplicaciones['total'] if (sumAplicaciones['total']!=None) else 0

        # Mientras la suma de aplicaciones sea mayor a los movimientos de ingresos sin el movimiento a eliminar, elimino la ultima aplicacion
        while(subtotalAplicaciones>subtotalMovimientos):
            # Elimino la aplicacion
            AplicacionesEncomienda.objects.filter(encomiendaProfesional__comitente_id=comitente_id).order_by('-fecha').first().delete()
            # Vuelvo a calcular al total de aplicaciones
            sumAplicaciones = AplicacionesEncomienda.objects.filter(encomiendaProfesional__comitente_id=comitente_id).aggregate(total=Sum(F('importe')))
            subtotalAplicaciones = sumAplicaciones['total'] if (sumAplicaciones['total']!=None) else 0
            
        obj.delete()

        return {True}
    else:
        raise ObjectDoesNotExist(comitente_id)