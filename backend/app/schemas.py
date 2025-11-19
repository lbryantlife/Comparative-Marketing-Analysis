"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
from uuid import UUID

from .models import PropertyRole


class ParsedProperty(BaseModel):
    """Parsed property from Excel."""
    label: str
    role: PropertyRole
    features: Dict[str, str]


class ParsedCMA(BaseModel):
    """Parsed CMA structure."""
    subject: ParsedProperty
    comparables: List[ParsedProperty]


class PropertyBase(BaseModel):
    """Base property schema."""
    role: PropertyRole
    label: Optional[str] = None
    mls_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    sqft: Optional[int] = None
    year_built: Optional[int] = None
    list_price: Optional[float] = None
    sale_price: Optional[float] = None
    price_per_sqft: Optional[float] = None
    dom: Optional[int] = None
    raw_features: Optional[Dict] = None
    adjustments: Optional[Dict] = None
    # New fields from CMA template
    stories: Optional[int] = None
    dining_areas: Optional[str] = None
    living_other_rms: Optional[str] = None
    exterior: Optional[str] = None
    updated: Optional[str] = None
    heating_ac: Optional[str] = None
    roof: Optional[str] = None
    kitchen_equip: Optional[str] = None
    fireplace_fence: Optional[str] = None
    extra_features: Optional[str] = None
    flooring: Optional[str] = None
    trees_lot_extras: Optional[str] = None
    sprinkler: Optional[str] = None
    location_rating: Optional[str] = None
    utility_rm: Optional[str] = None
    seller_paid_closing_costs: Optional[float] = None
    sale_date: Optional[datetime] = None
    adjusted_price: Optional[float] = None
    adjustment_amount: Optional[float] = None


class PropertyCreate(PropertyBase):
    """Property creation schema."""
    pass


class PropertyRead(PropertyBase):
    """Property read schema."""
    id: UUID
    cma_id: UUID

    class Config:
        from_attributes = True


class CMARecordBase(BaseModel):
    """Base CMA record schema."""
    agent_name: str
    agent_license: Optional[str] = None
    client_name: Optional[str] = None
    title: Optional[str] = None
    summary_json: Optional[Dict] = None


class CMARecordCreate(CMARecordBase):
    """CMA record creation schema."""
    properties: Optional[List[PropertyCreate]] = None
    parsed_cma: Optional[ParsedCMA] = None  # For form-based submission


class CMARecordRead(CMARecordBase):
    """CMA record read schema."""
    id: UUID
    created_at: datetime
    properties: List[PropertyRead] = []

    class Config:
        from_attributes = True


class CMASummary(BaseModel):
    """CMA summary response."""
    subject_label: str
    num_comparables: int
    notes: str
    suggested_list_price: Optional[float] = None
    adjusted_prices: Optional[List[float]] = None
    adjustments: Optional[List[float]] = None
