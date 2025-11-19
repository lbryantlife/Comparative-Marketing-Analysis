"""
DFW Area Appraisal Adjustments Configuration (2024-2025)
Based on Real Data-Driven Appraisal Adjustments table
"""

ADJUSTMENT_CONFIG = {
    "bathroom": {
        "under_300k": {"full": 5500, "half": 3000},
        "300k_599k": {"full": 6000, "half": 3000},
        "600k_999k": {"full": 8000, "half": 5000},
        "1m_plus": {"full": 12000, "half": 6250}
    },
    "garage": {
        "under_300k": 5000,
        "300k_599k": 8000,
        "600k_999k": 10000,
        "1m_plus": 14000
    },
    "pool": {
        "under_300k": 20000,
        "300k_599k": 20000,
        "600k_999k": 25000,
        "1m_plus": 31000
    },
    "fireplace": {"amount": 1500},  # Average of $1K-$2K
    "sprinkler": {"amount": 3000},  # Average of $2K-$4K
    "deck": {"amount": 800},
    "roof": {
        "per_year": -1000,  # Negative when comp is newer
        "max_adjustment": -10000  # Cap to match template behavior
    },
    "kitchen_equip": {
        "ss_premium": -5000  # Negative when comp has SS, subject doesn't
    }
}


def get_price_range(sale_price: float) -> str:
    """Determine price range for adjustment calculations."""
    if sale_price < 300000:
        return "under_300k"
    elif sale_price < 600000:
        return "300k_599k"
    elif sale_price < 1000000:
        return "600k_999k"
    else:
        return "1m_plus"

