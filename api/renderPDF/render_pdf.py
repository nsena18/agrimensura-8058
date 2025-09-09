from io import StringIO, BytesIO
from xhtml2pdf import pisa
from django.template.loader import get_template
from django.template import Context
from django.http import HttpResponse
from html import escape
from paradigma.utilities import list_reports

from datetime import date, datetime, timedelta

def render_to_pdf(template_src, context_dict):
    template = get_template(template_src)
    context = Context(context_dict)
    html  = template.render(context_dict)
    
    result = BytesIO()
    html_string = StringIO(html)
    pdf = pisa.pisaDocument(html_string, result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return HttpResponse('We had some errors<pre>%s</pre>' % escape(html))


def render_table_to_pdf(db_query, dto_drml, serializer,str_nombre):
    if dto_drml.mode != 3:
        db_query = dto_drml.FilterList(db_query)

    db_query = dto_drml.SortList(db_query)

    if dto_drml.mode != 3:
        db_query = dto_drml.LimitList(db_query)

    fields = [field['id'] for field in dto_drml.fields]

    serialized = serializer(db_query, many=True, fields=(fields), depth=(dto_drml.depth))


    if dto_drml.format == 'xls':
        return list_reports.file_default_export(serialized.data,str_nombre,dto_drml)

    pageSize="A4"
    if(dto_drml.landscape):
        pageSize= "A4 landscape"
    return render_to_pdf(
            'tabla.html',
            {
                'pageSize': pageSize,
                'titleReport': str_nombre,
                'data': list(db_query.values()),
                'fields': dto_drml.fields ,
            },

        )

# a partir de una lista
def render_table_to_pdf_lista(list_data, dto_drml, serializer,str_nombre):

    if dto_drml.format == 'xls':
        return list_reports.file_default_export(list_data,str_nombre,dto_drml)
        
    pageSize="A4"
    if(dto_drml.landscape):
        pageSize= "A4 landscape"
    return render_to_pdf(
            'tabla.html',
            {
                'pageSize': pageSize,
                'titleReport': str_nombre,
                'data': list_data,
                'fields': dto_drml.fields ,
            },

        )

# correccion export width
def render_table_to_pdf_ew(db_query, dto_drml, serializer, str_nombre, fecha_desde=None, fecha_hasta=None, templatehtml='tabla.html'):
    #Generar .xls
    if dto_drml.format == 'xls':
        fields = [field['id'] for field in dto_drml.fields]
        serialized = serializer(db_query, many=True, fields=(fields), depth=(dto_drml.depth))

        return list_reports.file_default_export(serialized.data,str_nombre,dto_drml)
    #Generar .pdf
    fieldsPdf = dto_drml.fields

    #Capturo el ancho de las columnas a exportar
    fieldsSize = 0
    for field in fieldsPdf:
        fieldsSize += int(field['exportWidth'].replace('%', ''))
    #Calculo el sobrante
    restoFieldsSize = (100 - fieldsSize)
    if (restoFieldsSize>0):
        count = 0
        #Si hay sobrante de tamaño recorro la lista de fieldsPdf y le sumo el porcentaje equitativo a exportWidth
        for field in fieldsPdf:
            count += 1
            if restoFieldsSize>0:
                #Si no es la ultima columna le sumo el porcentaje correspondiente
                if(count != len(fieldsPdf)):
                    sizeSum = int("{0:.0f}".format((100 - fieldsSize)/len(fieldsPdf)))
                    restoFieldsSize -= sizeSum
                else:
                    #Si es la ultima columna le sumo el resto
                    sizeSum = restoFieldsSize
                    restoFieldsSize = 0
                field['exportWidth'] = str(int(field['exportWidth'].replace('%', ''))+sizeSum)+'%'
            else:
                break

    data = list(db_query.values())

    pageSize="A4"
    if(dto_drml.landscape):
        pageSize= "A4 landscape"

    if(fecha_desde!=None):
        fecha_desde = datetime.strptime(fecha_desde, '%Y/%m/%d').strftime('%d/%m/%Y')
    
    if(fecha_hasta!=None):
        fecha_hasta = datetime.strptime(fecha_hasta, '%Y/%m/%d').strftime('%d/%m/%Y')

    dia = datetime.now().strftime('%d/%m/%Y')
    return render_to_pdf(
            templatehtml,
            {
                'pageSize': pageSize,
                'data': data,
                'fields': fieldsPdf,
                'fechaD' : fecha_desde,
                'fechaH': fecha_hasta,
                'titleReport': str_nombre,
                'dia': dia,
            },
        )