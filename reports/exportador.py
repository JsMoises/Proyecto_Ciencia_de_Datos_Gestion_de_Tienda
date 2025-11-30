from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import pandas as pd
from datetime import datetime

class Exportador:
    
    @staticmethod
    def exportar_pdf(datos, tipo, nombre_archivo=None):
        """Exporta datos a PDF"""
        if not nombre_archivo:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"reporte_{tipo}_{fecha}.pdf"
        
        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elementos = []
        styles = getSampleStyleSheet()
        
        # Título
        titulo = Paragraph(f"<b>Reporte de {tipo.capitalize()}</b>", styles['Title'])
        elementos.append(titulo)
        elementos.append(Spacer(1, 0.3*inch))
        
        # Fecha
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        fecha_p = Paragraph(f"Fecha de generación: {fecha_actual}", styles['Normal'])
        elementos.append(fecha_p)
        elementos.append(Spacer(1, 0.3*inch))
        
        # Tabla de datos
        if tipo == 'ventas':
            headers = [['ID', 'Cliente', 'Producto', 'Cantidad', 'Total', 'Fecha']]
            data = [[
                str(v.id),
                v.cliente.nombre if v.cliente else 'N/A',
                v.producto.nombre if v.producto else 'N/A',
                str(v.cantidad),
                f"${v.total:.2f}",
                v.fecha.strftime("%d/%m/%Y") if v.fecha else 'N/A'
            ] for v in datos]
        
        elif tipo == 'productos':
            headers = [['ID', 'Nombre', 'Precio', 'Stock', 'Categoría']]
            data = [[
                str(p.id),
                p.nombre,
                f"${p.precio:.2f}",
                str(p.stock),
                p.categoria
            ] for p in datos]
        
        elif tipo == 'clientes':
            headers = [['ID', 'Nombre', 'Email', 'Teléfono', 'Compras']]
            data = [[
                str(c.id),
                c.nombre,
                c.email,
                c.telefono or 'N/A',
                str(c.compras_totales)
            ] for c in datos]
        
        tabla = Table(headers + data)
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elementos.append(tabla)
        doc.build(elementos)
        
        return nombre_archivo
    
    @staticmethod
    def exportar_excel(datos, tipo, nombre_archivo=None):
        """Exporta datos a Excel"""
        if not nombre_archivo:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"reporte_{tipo}_{fecha}.xlsx"
        
        if tipo == 'ventas':
            df = pd.DataFrame([{
                'ID': v.id,
                'Cliente': v.cliente.nombre if v.cliente else 'N/A',
                'Producto': v.producto.nombre if v.producto else 'N/A',
                'Cantidad': v.cantidad,
                'Total': v.total,
                'Descuento': v.descuento,
                'Fecha': v.fecha.strftime("%d/%m/%Y %H:%M") if v.fecha else 'N/A'
            } for v in datos])
        
        elif tipo == 'productos':
            df = pd.DataFrame([{
                'ID': p.id,
                'Nombre': p.nombre,
                'Precio': p.precio,
                'Stock': p.stock,
                'Categoría': p.categoria
            } for p in datos])
        
        elif tipo == 'clientes':
            df = pd.DataFrame([{
                'ID': c.id,
                'Nombre': c.nombre,
                'Email': c.email,
                'Teléfono': c.telefono or 'N/A',
                'Compras Totales': c.compras_totales
            } for c in datos])
        
        df.to_excel(nombre_archivo, index=False, sheet_name=tipo.capitalize())
        
        return nombre_archivo