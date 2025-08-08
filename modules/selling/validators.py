def validate_quantity(quantity):
    try:
        val = int(quantity)
        return val > 0
    except Exception:
        return False

def validate_months(months):
    try:
        val = int(months)
        return 1 <= val <= 12
    except Exception:
        return False

def validate_down_payment(down_payment, total_price):
    try:
        val = float(down_payment)
        return 0 <= val <= total_price
    except Exception:
        return False
