from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime

def generate_receipt_pdf(order):
    """Generate a PDF receipt for an order"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, 
                          rightMargin=72, leftMargin=72,
                          topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    
    # Header
    elements.append(Paragraph("SUPERMARKET POS SYSTEM", title_style))
    elements.append(Paragraph("123 Main Street, City, State 12345", styles['Normal']))
    elements.append(Paragraph("Phone: (555) 123-4567", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Receipt Info
    receipt_data = [
        ['Receipt #:', order.order_number],
        ['Date:', order.created_at.strftime('%Y-%m-%d %H:%M:%S')],
        ['Cashier:', f'{order.staff.first_name} {order.staff.last_name}' if order.staff else 'N/A'],
        ['Customer:', f'{order.customer.first_name} {order.customer.last_name}' if order.customer else 'Walk-in Customer'],
        ['Payment:', order.payment_method.title()]
    ]
    
    receipt_table = Table(receipt_data, colWidths=[1.5*inch, 3*inch])
    receipt_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    elements.append(receipt_table)
    elements.append(Spacer(1, 20))
    
    # Items table
    item_data = [['Item', 'Qty', 'Price', 'Total']]
    
    for item in order.order_items:
        item_data.append([
            item.product.name,
            str(item.quantity),
            f'${item.unit_price:.2f}',
            f'${item.total_price:.2f}'
        ])
    
    # Add total row
    item_data.append(['', '', 'Total:', f'${order.total_amount:.2f}'])
    
    items_table = Table(item_data, colWidths=[3*inch, 0.8*inch, 1*inch, 1*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (0, 1), (0, -2), 'LEFT'),  # Item names left-aligned
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
    ]))
    
    elements.append(items_table)
    elements.append(Spacer(1, 20))
    
    # Footer
    elements.append(Paragraph("Thank you for your business!", styles['Normal']))
    elements.append(Paragraph("Please come again!", styles['Normal']))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer

def format_currency(amount):
    """Format amount as currency"""
    return f"${amount:.2f}"

def calculate_tax(amount, tax_rate=0.08):
    """Calculate tax amount"""
    return amount * tax_rate
