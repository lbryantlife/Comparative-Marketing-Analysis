"""PDF generation service."""
from ..schemas import ParsedCMA
from ..models import CMARecord
from weasyprint import HTML
from io import BytesIO
from typing import Optional
import html as html_escape


def generate_cma_pdf(parsed: ParsedCMA, cma_record: Optional[CMARecord] = None) -> bytes:
    """
    Generate CMA PDF (MVP version).
    
    For MVP, creates a simple HTML-based PDF using WeasyPrint.
    """
    # Helper function to safely escape and format values
    def safe_value(value):
        """Safely escape and format a value for HTML."""
        if value is None:
            return ""
        if isinstance(value, (int, float)):
            return str(value)
        return html_escape.escape(str(value))
    
    # Build simple HTML
    agent_info = ""
    if cma_record:
        agent_name = safe_value(cma_record.agent_name)
        agent_license = safe_value(cma_record.agent_license) if cma_record.agent_license else ""
        client_name = safe_value(cma_record.client_name) if cma_record.client_name else ""
        title = safe_value(cma_record.title) if cma_record.title else ""
        date_str = cma_record.created_at.strftime("%B %d, %Y") if cma_record.created_at else "N/A"
        
        agent_info = f"""
        <div class="section">
            <h2>Agent Information</h2>
            <p><strong>Agent Name:</strong> {agent_name}</p>
            {f'<p><strong>License:</strong> {agent_license}</p>' if agent_license else ''}
            {f'<p><strong>Client:</strong> {client_name}</p>' if client_name else ''}
            {f'<p><strong>Title:</strong> {title}</p>' if title else ''}
            <p><strong>Date:</strong> {date_str}</p>
        </div>
        """
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>CMA Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                padding: 20px;
            }}
            h1 {{
                color: #333;
                border-bottom: 2px solid #333;
                padding-bottom: 10px;
            }}
            .section {{
                margin: 20px 0;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 10px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }}
            th {{
                background-color: #f2f2f2;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <h1>Comparative Market Analysis (CMA)</h1>
        {agent_info}
        <div class="section">
            <h2>Subject Property</h2>
            <p><strong>Label:</strong> {parsed.subject.label}</p>
            <table>
                <tr>
                    <th>Feature</th>
                    <th>Value</th>
                </tr>
    """
    
    # Display key subject features in a structured table
    key_features = [
        ("Address", parsed.subject.features.get("address", "")),
        ("MLS Number", parsed.subject.features.get("mls_number", "")),
        ("Square Feet", parsed.subject.features.get("sqft", "")),
        ("Bedrooms", parsed.subject.features.get("bedrooms", "")),
        ("Bathrooms", parsed.subject.features.get("bathrooms", "")),
        ("Year Built", parsed.subject.features.get("year_built", "")),
        ("List Price", parsed.subject.features.get("list_price", "")),
        ("Price per Sq Ft", parsed.subject.features.get("price_per_sqft", "")),
    ]
    
    for key, value in key_features:
        if value:
            html_content += f"""
                <tr>
                    <td>{key}</td>
                    <td>{safe_value(value)}</td>
                </tr>
        """
    
    # Add other features
    key_feature_names = [f[0].lower().replace(" ", "_") for f in key_features]
    for key, value in parsed.subject.features.items():
        if key not in key_feature_names and value:
            html_content += f"""
                <tr>
                    <td>{key.replace('_', ' ').title()}</td>
                    <td>{safe_value(value)}</td>
                </tr>
        """
    
    html_content += """
            </table>
        </div>
        
        <div class="section">
            <h2>Comparable Properties</h2>
    """
    
    for idx, comp in enumerate(parsed.comparables):
        comp_sale_price = comp.features.get("sale_price") or comp.features.get("list_price", "")
        comp_adjustment = comp.features.get("adjustment_amount", "")
        comp_adjusted_price = comp.features.get("adjusted_price", "")
        comp_address = comp.features.get("address", "")
        
        # Get detailed adjustments breakdown if available
        adjustments_breakdown = None
        if cma_record:
            # Find the property in the database record
            from ..models import PropertyRole
            comp_prop = next((p for p in cma_record.properties if p.label == comp.label and p.role == PropertyRole.comp), None)
            if comp_prop and comp_prop.adjustments:
                adjustments_breakdown = comp_prop.adjustments
        
        html_content += f"""
            <h3>{safe_value(comp.label)}</h3>
            <table>
                <tr>
                    <th>Feature</th>
                    <th>Value</th>
                </tr>
                <tr>
                    <td><strong>Address</strong></td>
                    <td>{safe_value(comp_address)}</td>
                </tr>
                <tr>
                    <td><strong>Sale Price</strong></td>
                    <td>${safe_value(comp_sale_price) if comp_sale_price else "N/A"}</td>
                </tr>
        """
        
        # Add adjustment breakdown if available
        if adjustments_breakdown:
            adj_items = []
            if adjustments_breakdown.get("sqft", 0) != 0:
                adj_items.append(f"Sqft: ${adjustments_breakdown['sqft']:,.2f}")
            if adjustments_breakdown.get("bathrooms", 0) != 0:
                adj_items.append(f"Baths: ${adjustments_breakdown['bathrooms']:,.2f}")
            if adjustments_breakdown.get("roof", 0) != 0:
                adj_items.append(f"Roof: ${adjustments_breakdown['roof']:,.2f}")
            if adjustments_breakdown.get("kitchen_equip", 0) != 0:
                adj_items.append(f"Kitchen: ${adjustments_breakdown['kitchen_equip']:,.2f}")
            if adjustments_breakdown.get("deck", 0) != 0:
                adj_items.append(f"Deck: ${adjustments_breakdown['deck']:,.2f}")
            if adjustments_breakdown.get("garage", 0) != 0:
                adj_items.append(f"Garage: ${adjustments_breakdown['garage']:,.2f}")
            if adjustments_breakdown.get("pool", 0) != 0:
                adj_items.append(f"Pool: ${adjustments_breakdown['pool']:,.2f}")
            if adjustments_breakdown.get("fireplace", 0) != 0:
                adj_items.append(f"Fireplace: ${adjustments_breakdown['fireplace']:,.2f}")
            if adjustments_breakdown.get("sprinkler", 0) != 0:
                adj_items.append(f"Sprinkler: ${adjustments_breakdown['sprinkler']:,.2f}")
            
            if adj_items:
                breakdown_text = " | ".join(adj_items)
                total_adj = adjustments_breakdown.get("total", 0)
                html_content += f"""
                <tr style="background-color: #f0f0f0;">
                    <td><strong>Adjustment Breakdown</strong></td>
                    <td style="font-size: 0.9em;">{html_escape.escape(breakdown_text)}</td>
                </tr>
                <tr style="background-color: #e8f4f8;">
                    <td><strong>Total Adjustment</strong></td>
                    <td><strong>${total_adj:,.2f}</strong></td>
                </tr>
                """
        
        if comp_adjustment and not adjustments_breakdown:
            # Fallback to simple adjustment display for backward compatibility
            html_content += f"""
                <tr>
                    <td><strong>Adjustment</strong></td>
                    <td>${safe_value(comp_adjustment)}</td>
                </tr>
            """
        
        if comp_adjusted_price:
            html_content += f"""
                <tr style="background-color: #e8f4f8;">
                    <td><strong>Adjusted Price</strong></td>
                    <td><strong>${safe_value(comp_adjusted_price)}</strong></td>
                </tr>
            """
        
        # Add other key features
        other_features = [
            ("Square Feet", comp.features.get("sqft", "")),
            ("Bedrooms", comp.features.get("bedrooms", "")),
            ("Bathrooms", comp.features.get("bathrooms", "")),
            ("Date of Sale", comp.features.get("sale_date", "")),
        ]
        
        for key, value in other_features:
            if value:
                html_content += f"""
                <tr>
                    <td>{key}</td>
                    <td>{safe_value(value)}</td>
                </tr>
            """
        
        html_content += "</table>"
    
    # Add suggested price if available
    if cma_record and cma_record.properties:
        from ..models import PropertyRole
        comps_with_adjusted = [p for p in cma_record.properties if p.role == PropertyRole.comp and p.adjusted_price]
        if comps_with_adjusted:
            suggested_price = sum(float(p.adjusted_price) for p in comps_with_adjusted) / len(comps_with_adjusted)
            html_content += f"""
        <div class="section" style="background-color: #f0f8ff; padding: 20px; border: 2px solid #0066cc;">
            <h2 style="color: #0066cc;">Suggested List Price</h2>
            <p style="font-size: 24px; font-weight: bold; color: #0066cc;">
                ${suggested_price:,.2f}
            </p>
            <p style="color: #666;">Average of {len(comps_with_adjusted)} adjusted comparable{'' if len(comps_with_adjusted) == 1 else 's'}</p>
        </div>
    """
    
    html_content += """
        </div>
    </body>
    </html>
    """
    
    # Generate PDF
    try:
        # Generate PDF using WeasyPrint
        # Create HTML document from string
        html_doc = HTML(string=html_content)
        
        # Generate PDF bytes
        # write_pdf() can write to a file-like object or return bytes
        # Try writing to BytesIO first, then get the value
        pdf_buffer = BytesIO()
        html_doc.write_pdf(pdf_buffer)
        pdf_bytes = pdf_buffer.getvalue()
        pdf_buffer.close()
        
        # Validate PDF
        if not pdf_bytes:
            raise ValueError("WeasyPrint returned empty PDF bytes")
        
        if len(pdf_bytes) < 100:
            raise ValueError(f"Generated PDF is too small ({len(pdf_bytes)} bytes) - likely invalid")
        
        # Verify PDF header (PDF files start with %PDF)
        if not pdf_bytes.startswith(b'%PDF'):
            raise ValueError(f"Generated file does not have valid PDF header. First 20 bytes: {pdf_bytes[:20]}")
        
        return pdf_bytes
    except Exception as e:
        # Log the error with more details
        import logging
        import traceback
        logging.error(f"PDF generation failed: {str(e)}")
        logging.error(f"HTML content length: {len(html_content)}")
        logging.error(f"HTML preview (first 500 chars): {html_content[:500]}")
        logging.error(f"Traceback: {traceback.format_exc()}")
        raise ValueError(f"Failed to generate PDF: {str(e)}") from e

