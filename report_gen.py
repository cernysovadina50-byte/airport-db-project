import io
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('DejaVuSans', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))

def generate_pdf(data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []
    
    style = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=style['Heading1'], fontName='DejaVuSans', fontSize=16)
    
    title = Paragraph("Отчет: Проданные билеты", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    headers = ['ID', 'Пассажир', 'Рейс', 'Место', 'Цена', 'Статус']
    table_data = [headers]
    for row in data:
        table_data.append([str(x) for x in row])
        
    table = Table(table_data, colWidths=[40, 200, 80, 60, 80, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'DejaVuSans'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generate_excel(data):
    buffer = io.BytesIO()
    headers = ['ID', 'Пассажир', 'Рейс', 'Место', 'Цена', 'Статус']
    df = pd.DataFrame(data, columns=headers)
    
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Билеты')
        
    buffer.seek(0)
    return buffer
