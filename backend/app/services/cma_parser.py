"""CMA Excel parser service."""
import pandas as pd
from typing import BinaryIO
from ..schemas import ParsedCMA, ParsedProperty
from ..models import PropertyRole
import re


def slugify(text: str) -> str:
    """Convert text to snake_case slug."""
    if not text or not isinstance(text, str):
        return ""
    # Convert to lowercase, replace spaces/special chars with underscores
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '_', text)
    return text


def parse_cma_xlsx(file_obj: BinaryIO) -> ParsedCMA:
    """
    Parse CMA Excel file.
    
    Expected layout:
    - Sheet 0
    - Header row where column 0 == "Features"
    - Column 0: Feature names
    - Column 1: Subject property
    - Column 2: Sale #1 (comp)
    - Column 4: Sale #2 (comp)
    - Column 6: Sale #3 (comp)
    """
    try:
        # Read Excel file
        df = pd.read_excel(file_obj, sheet_name=0, header=None)
        
        # Find header row where column 0 == "Features"
        header_row_idx = None
        for idx, row in df.iterrows():
            if pd.notna(row.iloc[0]) and str(row.iloc[0]).strip().lower() == "features":
                header_row_idx = idx
                break
        
        if header_row_idx is None:
            raise ValueError("Could not find 'Features' header row in Excel file")
        
        # Extract data rows (skip header row)
        data_rows = df.iloc[header_row_idx + 1:]
        
        # Build subject property
        subject_features = {}
        comparables_features = [{}, {}, {}]  # For Sale #1, Sale #2, Sale #3
        
        # Column mapping: 0=feature, 1=subject, 2=sale1, 4=sale2, 6=sale3
        comp_columns = [2, 4, 6]
        
        for _, row in data_rows.iterrows():
            feature_name = row.iloc[0]
            
            # Skip blank feature rows
            if pd.isna(feature_name) or str(feature_name).strip() == "":
                continue
            
            # Slugify feature name
            feature_key = slugify(str(feature_name))
            if not feature_key:
                continue
            
            # Extract subject value (column 1)
            subject_value = row.iloc[1] if len(row) > 1 else None
            if pd.notna(subject_value):
                subject_features[feature_key] = str(subject_value).strip()
            
            # Extract comparable values
            for comp_idx, col_idx in enumerate(comp_columns):
                if len(row) > col_idx:
                    comp_value = row.iloc[col_idx]
                    if pd.notna(comp_value):
                        comparables_features[comp_idx][feature_key] = str(comp_value).strip()
        
        # Build ParsedProperty objects
        subject = ParsedProperty(
            label="Subject",
            role=PropertyRole.subject,
            features=subject_features
        )
        
        comparables = []
        for idx, comp_features in enumerate(comparables_features):
            if comp_features:  # Only add if has features
                comparables.append(
                    ParsedProperty(
                        label=f"Sale #{idx + 1}",
                        role=PropertyRole.comp,
                        features=comp_features
                    )
                )
        
        return ParsedCMA(subject=subject, comparables=comparables)
        
    except Exception as e:
        raise ValueError(f"Failed to parse CMA Excel file: {str(e)}")

