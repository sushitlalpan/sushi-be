from decimal import Decimal

from backend.fastapi.models.sales import Sales
from backend.fastapi.schemas.sales import SalesCreate, SalesRead


def test_calculate_totals_includes_itpv_after_card_refunds():
    sales = Sales(
        card_itpv=Decimal("800.00"),
        card_refund=Decimal("25.00"),
        card_kiwi=Decimal("300.00"),
        transfer_amt=Decimal("50.00"),
        cash_amt=Decimal("500.00"),
        cash_refund=Decimal("24.50"),
        sales_total=Decimal("1250.50"),
        payments_nbr=25,
        kiwi_fee_total=Decimal("12.50"),
    )

    sales.calculate_totals()

    assert sales.itpv_minus_refund == Decimal("775.00")


def test_itpv_minus_refund_is_read_only_in_sales_schemas():
    assert "itpv_minus_refund" not in SalesCreate.model_fields
    assert "itpv_minus_refund" in SalesRead.model_fields
