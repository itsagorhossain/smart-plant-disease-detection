"""Confirmation logic only; does not detect unsupported images."""
SUPPORTED = ("Rice", "Tomato")

def crop_options(suggested):
    return [*SUPPORTED, "Other"] if suggested in SUPPORTED else ["Other"]

def can_assess(suggested, choice, confirmed):
    return suggested in SUPPORTED and choice == suggested and confirmed is True
