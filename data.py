"""
data.py - Mock data for providers and appointments
"""

PROVIDERS = [
    {
        "id": 1,
        "name": "Jean David",
        "specialty": "Family Medicine",
        "available_slots": [
            "2024-11-15 09:00 AM",
            "2024-11-15 02:00 PM",
            "2024-11-16 10:00 AM",
            "2024-11-16 03:30 PM"
        ]
    },
    {
        "id": 2,
        "name": "Mike Chen",
        "specialty": "Internal Medicine",
        "available_slots": [
            "2024-11-15 10:30 AM",
            "2024-11-15 01:00 PM",
            "2024-11-17 09:00 AM",
            "2024-11-17 02:00 PM"
        ]
    },
    {
        "id": 3,
        "name": "June Alva",
        "specialty": "Pediatrics",
        "available_slots": [
            "2024-11-15 11:00 AM",
            "2024-11-16 09:30 AM",
            "2024-11-16 01:30 PM",
            "2024-11-18 10:00 AM"
        ]
    }
]

def get_providers():
    """Return list of available providers"""
    return PROVIDERS

def get_provider_by_id(provider_id):
    """Get specific provider by ID"""
    for provider in PROVIDERS:
        if provider["id"] == provider_id:
            return provider
    return None