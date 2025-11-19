"""SQLAlchemy database models."""
from sqlalchemy import Column, String, Integer, Float, Numeric, DateTime, Date, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from .database import Base


class PropertyRole(str, enum.Enum):
    """Property role enum."""
    subject = "subject"
    comp = "comp"


class CMARecord(Base):
    """CMA record model."""
    __tablename__ = "cma_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_name = Column(String, nullable=False)
    agent_license = Column(String, nullable=True)
    client_name = Column(String, nullable=True)
    title = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    summary_json = Column(JSON, nullable=True)

    # Relationship
    properties = relationship("Property", back_populates="cma_record", cascade="all, delete-orphan")


class Property(Base):
    """Property model."""
    __tablename__ = "properties"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cma_id = Column(UUID(as_uuid=True), ForeignKey("cma_records.id"), nullable=False)
    role = Column(Enum(PropertyRole), nullable=False)
    label = Column(String, nullable=True)
    mls_number = Column(String, nullable=True)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    zip_code = Column(String, nullable=True)
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Float, nullable=True)
    sqft = Column(Integer, nullable=True)
    year_built = Column(Integer, nullable=True)
    list_price = Column(Numeric(12, 2), nullable=True)
    sale_price = Column(Numeric(12, 2), nullable=True)
    price_per_sqft = Column(Numeric(10, 2), nullable=True)
    dom = Column(Integer, nullable=True)
    raw_features = Column(JSON, nullable=True)
    adjustments = Column(JSON, nullable=True)
    # New fields from CMA template
    stories = Column(Integer, nullable=True)
    dining_areas = Column(String, nullable=True)
    living_other_rms = Column(String, nullable=True)
    exterior = Column(String, nullable=True)
    updated = Column(String, nullable=True)  # "Yes"/"No"
    heating_ac = Column(String, nullable=True)
    roof = Column(String, nullable=True)
    kitchen_equip = Column(String, nullable=True)
    fireplace_fence = Column(String, nullable=True)
    extra_features = Column(String, nullable=True)
    flooring = Column(String, nullable=True)
    trees_lot_extras = Column(String, nullable=True)
    sprinkler = Column(String, nullable=True)  # "Yes"/"No"
    location_rating = Column(String, nullable=True)  # "Superior"/"Inferior"/"Equal"
    utility_rm = Column(String, nullable=True)
    seller_paid_closing_costs = Column(Numeric(12, 2), nullable=True)
    sale_date = Column(Date, nullable=True)
    adjusted_price = Column(Numeric(12, 2), nullable=True)
    adjustment_amount = Column(Numeric(12, 2), nullable=True)

    # Relationship
    cma_record = relationship("CMARecord", back_populates="properties")

