
from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount):
    """
    Calculate Wiremit's transfer fee.

    Fee is 3% of the amount,
    with a minimum fee of USD 2.00.
    """

    amount = Decimal(str(amount))

    percentage_fee = amount * Decimal("0.03")

    minimum_fee = Decimal("2.00")

    fee = max(percentage_fee, minimum_fee)

    # Round to two decimal places
    fee = fee.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return fee