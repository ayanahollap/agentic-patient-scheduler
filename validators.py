"""
validators.py - Validation functions for patient data
"""

import re
from datetime import datetime

def validate_name(name):
    """
    Validate patient name
    
    Rules:
    - At least 2 characters
    - Only letters, spaces, hyphens, apostrophes
    - At least one space (first and last name)
    
    Returns:
        dict: {"valid": bool, "message": str}
    """
    if not name or len(name.strip()) < 2:
        return {
            "valid": False,
            "message": "Name must be at least 2 characters"
        }
    
    # Check for valid characters (letters, spaces, hyphens, apostrophes)
    if not re.match(r"^[a-zA-Z\s\-']+$", name):
        return {
            "valid": False,
            "message": "Name can only contain letters, spaces, hyphens, and apostrophes"
        }
    
    # Check for at least one space (first and last name)
    if " " not in name.strip():
        return {
            "valid": False,
            "message": "Please provide both first and last name"
        }
    
    return {
        "valid": True,
        "message": "Name is valid"
    }

def validate_date_of_birth(dob_string):
    """
    Validate date of birth
    
    Rules:
    - Format: MM/DD/YYYY
    - Must be a real date
    - Person must be between 0 and 120 years old
    
    Returns:
        dict: {"valid": bool, "message": str}
    """
    if not dob_string or "/" not in dob_string:
        return {
            "valid": False,
            "message": "Date must be in MM/DD/YYYY format"
        }
    
    try:
        # Try to parse the date
        dob = datetime.strptime(dob_string, "%m/%d/%Y")
        
        # Check if date is in the future
        if dob > datetime.now():
            return {
                "valid": False,
                "message": "Date of birth cannot be in the future"
            }
        
        # Check if person is too old (more than 120 years)
        age = (datetime.now() - dob).days / 365.25
        if age > 120:
            return {
                "valid": False,
                "message": "Please check the year - person would be over 120 years old"
            }
        
        return {
            "valid": True,
            "message": "Date is valid"
        }
    
    except ValueError:
        return {
            "valid": False,
            "message": "Invalid date. Use MM/DD/YYYY format (e.g., 01/15/1990)"
        }

def validate_insurance_payer(payer_name):
    """
    Validate insurance payer name
    
    Rules:
    - At least 2 characters
    - Only letters, numbers, spaces, and common punctuation
    
    Returns:
        dict: {"valid": bool, "message": str}
    """
    if not payer_name or len(payer_name.strip()) < 2:
        return {
            "valid": False,
            "message": "Insurance company name must be at least 2 characters"
        }
    
    # Check for mostly letters (allow some numbers for things like "Blue Cross Blue Shield 360")
    if not re.match(r"^[a-zA-Z0-9\s\-&.]+$", payer_name):
        return {
            "valid": False,
            "message": "Insurance name contains invalid characters"
        }
    
    # Check that it's not all numbers
    if payer_name.strip().replace(" ", "").isdigit():
        return {
            "valid": False,
            "message": "Insurance company name cannot be only numbers"
        }
    
    return {
        "valid": True,
        "message": "Insurance payer is valid"
    }

def validate_insurance_id(insurance_id):
    """
    Validate insurance ID
    
    Rules:
    - Can be letters, numbers, hyphens
    - At least 3 characters
    - Optional field (handled by caller)
    
    Returns:
        dict: {"valid": bool, "message": str}
    """
    if not insurance_id or len(insurance_id.strip()) < 3:
        return {
            "valid": False,
            "message": "Insurance ID must be at least 3 characters"
        }
    
    # Allow letters, numbers, and hyphens
    if not re.match(r"^[a-zA-Z0-9\-]+$", insurance_id):
        return {
            "valid": False,
            "message": "Insurance ID can only contain letters, numbers, and hyphens"
        }
    
    return {
        "valid": True,
        "message": "Insurance ID is valid"
    }

def validate_chief_complaint(complaint):
    """
    Validate chief complaint/reason for visit
    
    Rules:
    - At least 3 characters
    - Cannot be just punctuation or symbols
    
    Returns:
        dict: {"valid": bool, "message": str}
    """
    if not complaint or len(complaint.strip()) < 3:
        return {
            "valid": False,
            "message": "Please provide a reason for your visit (at least 3 characters)"
        }
    
    # Check it's not just symbols/punctuation
    # Must have at least one letter
    if not re.search(r'[a-zA-Z]', complaint):
        return {
            "valid": False,
            "message": "Please describe your symptoms or reason for visit"
        }
    
    return {
        "valid": True,
        "message": "Complaint is valid"
    }

def validate_address(street, city, state, zip_code):
    """
    Validate address components
    
    Rules:
    - Street: at least 5 characters
    - City: at least 2 characters, only letters and spaces
    - State: exactly 2 letters
    - ZIP: exactly 5 digits
    
    Returns:
        dict: {"valid": bool, "message": str, "formatted_address": str}
    """
    
    # Validate street
    if not street or len(street.strip()) < 5:
        return {
            "valid": False,
            "message": "Street address must be at least 5 characters",
            "formatted_address": None
        }
    
    # Street should contain at least one number (house number)
    if not re.search(r'\d', street):
        return {
            "valid": False,
            "message": "Street address should include a house number",
            "formatted_address": None
        }
    
    # Validate city
    if not city or len(city.strip()) < 2:
        return {
            "valid": False,
            "message": "City name must be at least 2 characters",
            "formatted_address": None
        }
    
    # City should only have letters and spaces
    if not re.match(r"^[a-zA-Z\s]+$", city):
        return {
            "valid": False,
            "message": "City name should only contain letters and spaces",
            "formatted_address": None
        }
    
    # Validate state (must be 2 letters)
    if not state or len(state.strip()) != 2:
        return {
            "valid": False,
            "message": "State must be 2 letters (e.g., CA, NY, IN)",
            "formatted_address": None
        }
    
    if not state.isalpha():
        return {
            "valid": False,
            "message": "State abbreviation must be letters only",
            "formatted_address": None
        }
    
    # Validate ZIP (must be 5 digits)
    if not zip_code or len(zip_code.strip()) != 5:
        return {
            "valid": False,
            "message": "ZIP code must be exactly 5 digits",
            "formatted_address": None
        }
    
    if not zip_code.isdigit():
        return {
            "valid": False,
            "message": "ZIP code must contain only numbers",
            "formatted_address": None
        }
    
    # All validation passed - format the address
    formatted = f"{street.strip()}, {city.strip()}, {state.upper().strip()} {zip_code}"
    return {
        "valid": True,
        "message": "Address validated successfully",
        "formatted_address": formatted
    }