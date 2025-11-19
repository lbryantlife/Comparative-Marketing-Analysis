"""CMA calculation engine."""
from ..schemas import ParsedCMA, CMASummary
from typing import List, Dict
from .adjustment_config import ADJUSTMENT_CONFIG, get_price_range
import re


def calculate_sqft_adjustment(subject_sqft: float, comp_sqft: float, comp_price_per_sqft: float) -> float:
    """
    Calculate square footage adjustment per template formula:
    (Subject sqft - Sale sqft) - 100 = X
    X * price/sqft of Sale = Y
    Y/2 = Adjustment price
    
    Only adjusts if difference > 100 sqft.
    Handles both positive and negative differences correctly.
    """
    sqft_diff = subject_sqft - comp_sqft
    
    # No adjustment if difference <= 100 sqft (tolerance)
    if abs(sqft_diff) <= 100:
        return 0.0
    
    # Calculate excess beyond tolerance: max(0, abs(delta) - 100)
    excess = abs(sqft_diff) - 100
    
    # Calculate adjustment per sqft (half of comp's price per sqft)
    adj_per_sqft = comp_price_per_sqft * 0.5
    
    # Apply sign: if subject is larger (delta > 0), adjust comp up (positive)
    # If subject is smaller (delta < 0), adjust comp down (negative)
    if sqft_diff > 0:
        # Subject larger → comp is inferior → adjust comp up
        adjustment = excess * adj_per_sqft
    else:
        # Subject smaller → comp is superior → adjust comp down
        adjustment = -excess * adj_per_sqft
    
    return adjustment


def calculate_adjusted_price(comp_sale_price: float, adjustment: float) -> float:
    """Calculate adjusted price: Sale Price + Adjustment"""
    return comp_sale_price + adjustment


def calculate_bathroom_adjustment(subject_baths: float, comp_baths: float, price_range: str) -> float:
    """
    Calculate bathroom adjustment based on full and half bathroom differences.
    
    Formula: (full_diff × full_rate) + (half_diff × half_rate)
    """
    if not subject_baths or not comp_baths:
        return 0.0
    
    # Split into full and half baths
    subject_full = int(subject_baths)
    subject_half = 1 if (subject_baths - subject_full) >= 0.5 else 0
    
    comp_full = int(comp_baths)
    comp_half = 1 if (comp_baths - comp_full) >= 0.5 else 0
    
    # Calculate differences
    full_diff = subject_full - comp_full
    half_diff = subject_half - comp_half
    
    # Get rates for price range
    bathroom_config = ADJUSTMENT_CONFIG["bathroom"].get(price_range, ADJUSTMENT_CONFIG["bathroom"]["300k_599k"])
    full_rate = bathroom_config["full"]
    half_rate = bathroom_config["half"]
    
    # Calculate adjustment
    adjustment = (full_diff * full_rate) + (half_diff * half_rate)
    return adjustment


def calculate_roof_adjustment(subject_roof: str, comp_roof: str) -> float:
    """
    Calculate roof adjustment based on year difference.
    Formula: (comp_year - subject_year) × -1000, capped at -$10,000
    """
    if not subject_roof or not comp_roof:
        return 0.0
    
    # Extract year from roof field (e.g., "2007", "2017", "Roof 2019")
    def extract_year(roof_str: str) -> int:
        # Try to find 4-digit year
        match = re.search(r'\b(19|20)\d{2}\b', str(roof_str))
        if match:
            return int(match.group())
        return None
    
    subject_year = extract_year(subject_roof)
    comp_year = extract_year(comp_roof)
    
    if not subject_year or not comp_year:
        return 0.0
    
    # Calculate per-year adjustment
    year_diff = comp_year - subject_year
    per_year = ADJUSTMENT_CONFIG["roof"]["per_year"]
    adjustment = year_diff * per_year
    
    # Apply cap
    max_adj = ADJUSTMENT_CONFIG["roof"]["max_adjustment"]
    if adjustment < max_adj:
        adjustment = max_adj
    
    return adjustment


def calculate_kitchen_adjustment(subject_kitchen: str, comp_kitchen: str) -> float:
    """
    Calculate kitchen equipment adjustment.
    -$5,000 if comp has SS and subject doesn't
    +$5,000 if subject has SS and comp doesn't
    """
    if not subject_kitchen or not comp_kitchen:
        return 0.0
    
    subject_has_ss = "ss" in str(subject_kitchen).lower()
    comp_has_ss = "ss" in str(comp_kitchen).lower()
    
    if comp_has_ss and not subject_has_ss:
        return ADJUSTMENT_CONFIG["kitchen_equip"]["ss_premium"]
    elif subject_has_ss and not comp_has_ss:
        return -ADJUSTMENT_CONFIG["kitchen_equip"]["ss_premium"]
    
    return 0.0


def calculate_deck_adjustment(subject_deck: str, comp_deck: str) -> float:
    """
    Calculate deck adjustment.
    +$800 if subject has deck, comp doesn't
    -$800 if comp has deck, subject doesn't
    """
    if not subject_deck or not comp_deck:
        return 0.0
    
    def has_deck(value: str) -> bool:
        val = str(value).lower().strip()
        return val in ["y", "yes", "1", "true"]
    
    subject_has = has_deck(subject_deck)
    comp_has = has_deck(comp_deck)
    
    if subject_has and not comp_has:
        return ADJUSTMENT_CONFIG["deck"]["amount"]
    elif comp_has and not subject_has:
        return -ADJUSTMENT_CONFIG["deck"]["amount"]
    
    return 0.0


def calculate_garage_adjustment(subject_garage: str, comp_garage: str, price_range: str) -> float:
    """
    Calculate garage adjustment based on bay difference.
    Extracts number from garage string and applies per-bay rate.
    """
    if not subject_garage or not comp_garage:
        return 0.0
    
    def extract_garage_count(garage_str: str) -> int:
        # Try to extract number (e.g., "2", "3 car", "2-car")
        match = re.search(r'\b(\d+)\b', str(garage_str))
        if match:
            return int(match.group())
        return 0
    
    subject_bays = extract_garage_count(subject_garage)
    comp_bays = extract_garage_count(comp_garage)
    
    if subject_bays == 0 or comp_bays == 0:
        return 0.0
    
    bay_diff = subject_bays - comp_bays
    per_bay_rate = ADJUSTMENT_CONFIG["garage"].get(price_range, ADJUSTMENT_CONFIG["garage"]["300k_599k"])
    
    return bay_diff * per_bay_rate


def calculate_pool_adjustment(subject_pool: str, comp_pool: str, price_range: str) -> float:
    """
    Calculate pool adjustment.
    +pool_amount if subject has pool, comp doesn't
    -pool_amount if comp has pool, subject doesn't
    """
    if not subject_pool or not comp_pool:
        return 0.0
    
    def has_pool(value: str) -> bool:
        val = str(value).lower().strip()
        return val in ["y", "yes", "1", "true", "pool"]
    
    subject_has = has_pool(subject_pool)
    comp_has = has_pool(comp_pool)
    
    pool_amount = ADJUSTMENT_CONFIG["pool"].get(price_range, ADJUSTMENT_CONFIG["pool"]["300k_599k"])
    
    if subject_has and not comp_has:
        return pool_amount
    elif comp_has and not subject_has:
        return -pool_amount
    
    return 0.0


def calculate_fireplace_adjustment(subject_fireplace: str, comp_fireplace: str) -> float:
    """
    Calculate fireplace adjustment.
    Extracts count from fireplace_fence field and applies $1,500 per fireplace difference.
    """
    if not subject_fireplace or not comp_fireplace:
        return 0.0
    
    def extract_fireplace_count(value: str) -> int:
        # Look for number before "fireplace" or just a number
        match = re.search(r'(\d+)\s*(?:fireplace|fp)', str(value).lower())
        if match:
            return int(match.group(1))
        # If it's just a number, use it
        match = re.search(r'^\s*(\d+)\s*$', str(value))
        if match:
            return int(match.group(1))
        # If contains "1" or "one", assume 1
        if "1" in str(value) or "one" in str(value).lower():
            return 1
        return 0
    
    subject_count = extract_fireplace_count(subject_fireplace)
    comp_count = extract_fireplace_count(comp_fireplace)
    
    if subject_count == 0 and comp_count == 0:
        return 0.0
    
    fireplace_diff = subject_count - comp_count
    fireplace_rate = ADJUSTMENT_CONFIG["fireplace"]["amount"]
    
    return fireplace_diff * fireplace_rate


def calculate_sprinkler_adjustment(subject_sprinkler: str, comp_sprinkler: str) -> float:
    """
    Calculate sprinkler adjustment.
    +$3,000 if subject has sprinkler, comp doesn't
    -$3,000 if comp has sprinkler, subject doesn't
    """
    if not subject_sprinkler or not comp_sprinkler:
        return 0.0
    
    def has_sprinkler(value: str) -> bool:
        val = str(value).lower().strip()
        return val in ["y", "yes", "1", "true"]
    
    subject_has = has_sprinkler(subject_sprinkler)
    comp_has = has_sprinkler(comp_sprinkler)
    
    sprinkler_amount = ADJUSTMENT_CONFIG["sprinkler"]["amount"]
    
    if subject_has and not comp_has:
        return sprinkler_amount
    elif comp_has and not subject_has:
        return -sprinkler_amount
    
    return 0.0


def calculate_all_adjustments(subject: Dict, comp: Dict, comp_sale_price: float) -> Dict[str, float]:
    """
    Calculate all adjustments for a comparable property.
    
    Returns dict with individual adjustments and total:
    {
        "sqft": 100770.00,
        "bathrooms": 5500.00,
        "roof": -10000.00,
        "kitchen_equip": -5000.00,
        "deck": 800.00,
        "garage": 0.00,
        "pool": 0.00,
        "fireplace": 0.00,
        "sprinkler": 0.00,
        "total": 92070.00
    }
    """
    adjustments = {
        "sqft": 0.0,
        "bathrooms": 0.0,
        "roof": 0.0,
        "kitchen_equip": 0.0,
        "deck": 0.0,
        "garage": 0.0,
        "pool": 0.0,
        "fireplace": 0.0,
        "sprinkler": 0.0,
    }
    
    # Get price range
    price_range = get_price_range(comp_sale_price)
    
    # Square footage adjustment
    subject_sqft = float(subject.get("sqft", 0) or 0)
    comp_sqft = float(comp.get("sqft", 0) or 0)
    comp_price_per_sqft = float(comp.get("price_per_sqft", 0) or 0)
    
    if comp_price_per_sqft == 0 and comp_sqft > 0 and comp_sale_price > 0:
        comp_price_per_sqft = comp_sale_price / comp_sqft
    
    if subject_sqft > 0 and comp_sqft > 0 and comp_price_per_sqft > 0:
        adjustments["sqft"] = calculate_sqft_adjustment(subject_sqft, comp_sqft, comp_price_per_sqft)
    
    # Bathroom adjustment
    subject_baths = float(subject.get("bathrooms", 0) or 0)
    comp_baths = float(comp.get("bathrooms", 0) or 0)
    if subject_baths > 0 and comp_baths > 0:
        adjustments["bathrooms"] = calculate_bathroom_adjustment(subject_baths, comp_baths, price_range)
    
    # Roof adjustment
    subject_roof = subject.get("roof", "")
    comp_roof = comp.get("roof", "")
    if subject_roof and comp_roof:
        adjustments["roof"] = calculate_roof_adjustment(subject_roof, comp_roof)
    
    # Kitchen adjustment
    subject_kitchen = subject.get("kitchen_equip", "")
    comp_kitchen = comp.get("kitchen_equip", "")
    if subject_kitchen and comp_kitchen:
        adjustments["kitchen_equip"] = calculate_kitchen_adjustment(subject_kitchen, comp_kitchen)
    
    # Deck adjustment - check extra_features for "deck" mention
    # Deck might be stored as a separate field or mentioned in extra_features
    subject_deck = subject.get("deck", "")
    comp_deck = comp.get("deck", "")
    
    # If not found, check extra_features for "deck" mention
    if not subject_deck:
        subject_extra = str(subject.get("extra_features", "")).lower()
        subject_deck = "Y" if "deck" in subject_extra else "N"
    if not comp_deck:
        comp_extra = str(comp.get("extra_features", "")).lower()
        comp_deck = "Y" if "deck" in comp_extra else "N"
    
    if subject_deck and comp_deck:
        adjustments["deck"] = calculate_deck_adjustment(str(subject_deck), str(comp_deck))
    
    # Garage adjustment
    subject_garage = subject.get("garage", "")
    comp_garage = comp.get("garage", "")
    if subject_garage and comp_garage:
        adjustments["garage"] = calculate_garage_adjustment(subject_garage, comp_garage, price_range)
    
    # Pool adjustment
    subject_pool = subject.get("pool", "")
    comp_pool = comp.get("pool", "")
    if subject_pool and comp_pool:
        adjustments["pool"] = calculate_pool_adjustment(subject_pool, comp_pool, price_range)
    
    # Fireplace adjustment
    subject_fireplace = subject.get("fireplace_fence", "")
    comp_fireplace = comp.get("fireplace_fence", "")
    if subject_fireplace and comp_fireplace:
        adjustments["fireplace"] = calculate_fireplace_adjustment(subject_fireplace, comp_fireplace)
    
    # Sprinkler adjustment
    subject_sprinkler = subject.get("sprinkler", "")
    comp_sprinkler = comp.get("sprinkler", "")
    if subject_sprinkler and comp_sprinkler:
        adjustments["sprinkler"] = calculate_sprinkler_adjustment(subject_sprinkler, comp_sprinkler)
    
    # Calculate total
    adjustments["total"] = sum(adjustments.values())
    
    return adjustments


def compute_cma_summary(parsed: ParsedCMA) -> CMASummary:
    """
    Compute CMA summary with all adjustments and suggested price.
    
    Calculates:
    - All adjustments (sqft, bathrooms, roof, kitchen, deck, etc.) for each comparable
    - Adjusted prices
    - Average of adjusted comparables as suggested list price
    """
    # Get subject features
    subject_features = parsed.subject.features
    
    # Calculate adjustments and adjusted prices for each comparable
    adjusted_prices: List[float] = []
    adjustment_details: List[str] = []
    adjustments_list: List[float] = []
    
    for comp in parsed.comparables:
        comp_sale_price = float(comp.features.get("sale_price", 0) or comp.features.get("list_price", 0) or 0)
        
        if comp_sale_price == 0:
            continue
        
        # Calculate all adjustments
        all_adjustments = calculate_all_adjustments(subject_features, comp.features, comp_sale_price)
        
        # Get total adjustment
        total_adjustment = all_adjustments.get("total", 0.0)
        adjustments_list.append(total_adjustment)
        
        # Calculate adjusted price
        adjusted_price = calculate_adjusted_price(comp_sale_price, total_adjustment)
        adjusted_prices.append(adjusted_price)
        
        # Build detailed adjustment breakdown
        adj_breakdown = []
        if all_adjustments.get("sqft", 0) != 0:
            adj_breakdown.append(f"Sqft: ${all_adjustments['sqft']:,.2f}")
        if all_adjustments.get("bathrooms", 0) != 0:
            adj_breakdown.append(f"Baths: ${all_adjustments['bathrooms']:,.2f}")
        if all_adjustments.get("roof", 0) != 0:
            adj_breakdown.append(f"Roof: ${all_adjustments['roof']:,.2f}")
        if all_adjustments.get("kitchen_equip", 0) != 0:
            adj_breakdown.append(f"Kitchen: ${all_adjustments['kitchen_equip']:,.2f}")
        if all_adjustments.get("deck", 0) != 0:
            adj_breakdown.append(f"Deck: ${all_adjustments['deck']:,.2f}")
        if all_adjustments.get("garage", 0) != 0:
            adj_breakdown.append(f"Garage: ${all_adjustments['garage']:,.2f}")
        if all_adjustments.get("pool", 0) != 0:
            adj_breakdown.append(f"Pool: ${all_adjustments['pool']:,.2f}")
        if all_adjustments.get("fireplace", 0) != 0:
            adj_breakdown.append(f"Fireplace: ${all_adjustments['fireplace']:,.2f}")
        if all_adjustments.get("sprinkler", 0) != 0:
            adj_breakdown.append(f"Sprinkler: ${all_adjustments['sprinkler']:,.2f}")
        
        breakdown_str = " | ".join(adj_breakdown) if adj_breakdown else "No adjustments"
        adjustment_details.append(
            f"{comp.label}: ${comp_sale_price:,.0f} + ${total_adjustment:,.0f} = ${adjusted_price:,.0f} ({breakdown_str})"
        )
    
    # Calculate suggested list price (average of adjusted comparables)
    suggested_price = 0.0
    if adjusted_prices:
        suggested_price = sum(adjusted_prices) / len(adjusted_prices)
    
    # Build notes with calculation details
    notes_parts = [
        f"Suggested List Price: ${suggested_price:,.0f}",
        "",
        "Adjustments:",
    ]
    notes_parts.extend(adjustment_details)
    
    notes = "\n".join(notes_parts)
    
    return CMASummary(
        subject_label=parsed.subject.label,
        num_comparables=len(parsed.comparables),
        notes=notes,
        suggested_list_price=suggested_price if adjusted_prices else None,
        adjusted_prices=adjusted_prices if adjusted_prices else None,
        adjustments=adjustments_list if adjustments_list else None,
    )
