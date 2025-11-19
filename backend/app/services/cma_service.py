"""CMA database service."""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional
from datetime import datetime
from ..models import CMARecord, Property, PropertyRole
from ..schemas import CMARecordCreate, CMARecordRead, ParsedCMA, PropertyCreate
from .cma_engine import compute_cma_summary


def create_cma_record(db: Session, cma_data: CMARecordCreate) -> CMARecord:
    """
    Create a CMA record from form data or parsed CMA.
    
    If parsed_cma is provided, it will be used to create properties.
    Otherwise, properties from cma_data.properties will be used.
    """
    # Compute summary if parsed_cma is provided
    summary_json = None
    if cma_data.parsed_cma:
        summary = compute_cma_summary(cma_data.parsed_cma)
        summary_json = {
            "subject_label": summary.subject_label,
            "num_comparables": summary.num_comparables,
            "notes": summary.notes,
        }
    elif cma_data.summary_json:
        summary_json = cma_data.summary_json

    # Create CMA record
    db_cma = CMARecord(
        agent_name=cma_data.agent_name,
        agent_license=cma_data.agent_license,
        client_name=cma_data.client_name,
        title=cma_data.title,
        summary_json=summary_json,
    )
    db.add(db_cma)
    db.flush()  # Get the ID

    # Create properties
    if cma_data.parsed_cma:
        # Create subject property
        subject_features = cma_data.parsed_cma.subject.features
        subject_prop = Property(
            cma_id=db_cma.id,
            role=PropertyRole.subject,
            label=cma_data.parsed_cma.subject.label,
            raw_features=subject_features,
            **extract_property_fields(subject_features),
        )
        db.add(subject_prop)

        # Create comparable properties with all adjustments
        for comp in cma_data.parsed_cma.comparables:
            comp_features = comp.features
            comp_fields = extract_property_fields(comp_features)
            
            # Calculate all adjustments
            adjustment_amount = None
            adjusted_price = None
            adjustments_dict = None
            
            comp_sale_price = float(comp_features.get("sale_price", 0) or comp_features.get("list_price", 0) or 0)
            
            if comp_sale_price > 0:
                from .cma_engine import calculate_all_adjustments, calculate_adjusted_price
                
                # Calculate all adjustments
                adjustments_dict = calculate_all_adjustments(subject_features, comp_features, comp_sale_price)
                
                # Get total adjustment
                adjustment_amount = adjustments_dict.get("total", 0.0)
                adjusted_price = calculate_adjusted_price(comp_sale_price, adjustment_amount)
            
            comp_prop = Property(
                cma_id=db_cma.id,
                role=PropertyRole.comp,
                label=comp.label,
                raw_features=comp_features,
                adjustments=adjustments_dict,  # Store full adjustments dict
                adjustment_amount=adjustment_amount,  # Store total for backward compatibility
                adjusted_price=adjusted_price,
                **comp_fields,
            )
            db.add(comp_prop)
    elif cma_data.properties:
        # Create properties from PropertyCreate list
        for prop_data in cma_data.properties:
            prop = Property(
                cma_id=db_cma.id,
                **prop_data.model_dump(),
            )
            db.add(prop)

    db.commit()
    db.refresh(db_cma)
    return db_cma


def extract_property_fields(features: dict) -> dict:
    """Extract structured fields from features dict."""
    def safe_int(value: str) -> Optional[int]:
        try:
            return int(float(str(value).replace(',', '').replace('$', '').strip()))
        except (ValueError, AttributeError):
            return None

    def safe_float(value: str) -> Optional[float]:
        try:
            return float(str(value).replace(',', '').replace('$', '').strip())
        except (ValueError, AttributeError):
            return None

    def safe_date(value: str) -> Optional[datetime]:
        """Parse date string to datetime."""
        if not value:
            return None
        try:
            # Try common date formats
            for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"]:
                try:
                    return datetime.strptime(str(value).strip(), fmt)
                except ValueError:
                    continue
            return None
        except (ValueError, AttributeError):
            return None

    return {
        "mls_number": features.get("mls_number"),
        "address": features.get("address"),
        "city": features.get("city"),
        "state": features.get("state"),
        "zip_code": features.get("zip_code"),
        "bedrooms": safe_int(features.get("bedrooms", "")),
        "bathrooms": safe_float(features.get("bathrooms", "")),
        "sqft": safe_int(features.get("sqft", "")),
        "year_built": safe_int(features.get("year_built", "")),
        "list_price": safe_float(features.get("list_price", "")),
        "sale_price": safe_float(features.get("sale_price", "")),
        "price_per_sqft": safe_float(features.get("price_per_sqft", "")),
        "dom": safe_int(features.get("dom", "")),
        # New fields
        "stories": safe_int(features.get("stories", "")),
        "dining_areas": features.get("dining_areas"),
        "living_other_rms": features.get("living_other_rms"),
        "exterior": features.get("exterior"),
        "updated": features.get("updated"),
        "heating_ac": features.get("heating_ac"),
        "roof": features.get("roof"),
        "kitchen_equip": features.get("kitchen_equip"),
        "fireplace_fence": features.get("fireplace_fence"),
        "extra_features": features.get("extra_features"),
        "flooring": features.get("flooring"),
        "trees_lot_extras": features.get("trees_lot_extras"),
        "sprinkler": features.get("sprinkler"),
        "location_rating": features.get("location_rating"),
        "utility_rm": features.get("utility_rm"),
        "seller_paid_closing_costs": safe_float(features.get("seller_paid_closing_costs", "")),
        "sale_date": safe_date(features.get("sale_date", "")),
    }


def get_cma_record(db: Session, cma_id: UUID) -> Optional[CMARecord]:
    """Get CMA record by ID."""
    return db.query(CMARecord).filter(CMARecord.id == cma_id).first()


def list_cma_records(db: Session, agent_name: Optional[str] = None, limit: int = 100):
    """List CMA records, optionally filtered by agent name."""
    query = db.query(CMARecord)
    if agent_name:
        query = query.filter(CMARecord.agent_name == agent_name)
    return query.order_by(CMARecord.created_at.desc()).limit(limit).all()


def cma_record_to_parsed_cma(cma_record: CMARecord) -> ParsedCMA:
    """Convert a CMARecord from database to ParsedCMA format."""
    from ..schemas import ParsedProperty
    
    # Get subject property
    subject_prop = next((p for p in cma_record.properties if p.role == PropertyRole.subject), None)
    if not subject_prop:
        raise ValueError("Subject property not found in CMA record")
    
    subject_features = subject_prop.raw_features or {}
    # Add structured fields to features if not already present
    if subject_prop.address:
        subject_features['address'] = subject_prop.address
    if subject_prop.mls_number:
        subject_features['mls_number'] = subject_prop.mls_number
    if subject_prop.list_price:
        subject_features['list_price'] = str(subject_prop.list_price)
    if subject_prop.sale_price:
        subject_features['sale_price'] = str(subject_prop.sale_price)
    if subject_prop.sqft:
        subject_features['sqft'] = str(subject_prop.sqft)
    if subject_prop.price_per_sqft:
        subject_features['price_per_sqft'] = str(subject_prop.price_per_sqft)
    
    subject = ParsedProperty(
        label=subject_prop.label or "Subject",
        role=PropertyRole.subject,
        features=subject_features
    )
    
    # Get comparable properties
    comp_props = [p for p in cma_record.properties if p.role == PropertyRole.comp]
    comparables = []
    for comp_prop in comp_props:
        comp_features = comp_prop.raw_features or {}
        # Add structured fields
        if comp_prop.address:
            comp_features['address'] = comp_prop.address
        if comp_prop.mls_number:
            comp_features['mls_number'] = comp_prop.mls_number
        if comp_prop.list_price:
            comp_features['list_price'] = str(comp_prop.list_price)
        if comp_prop.sale_price:
            comp_features['sale_price'] = str(comp_prop.sale_price)
        if comp_prop.sqft:
            comp_features['sqft'] = str(comp_prop.sqft)
        if comp_prop.price_per_sqft:
            comp_features['price_per_sqft'] = str(comp_prop.price_per_sqft)
        
        # Add adjusted price and adjustment amount to features if available
        if comp_prop.adjusted_price is not None:
            comp_features['adjusted_price'] = str(comp_prop.adjusted_price)
        if comp_prop.adjustment_amount is not None:
            comp_features['adjustment_amount'] = str(comp_prop.adjustment_amount)
        
        comparables.append(
            ParsedProperty(
                label=comp_prop.label or "Comparable",
                role=PropertyRole.comp,
                features=comp_features
            )
        )
    
    return ParsedCMA(subject=subject, comparables=comparables)

