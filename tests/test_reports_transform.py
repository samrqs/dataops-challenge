import pytest

from src.reports.reports_transform import format_transaction_date


def test_format_transaction_date_from_api():
    """Converte a data original da API para dd/mm/aaaa."""

    result = format_transaction_date("2026-10-30 17:18:22")

    assert result == "30/10/2026"


def test_format_transaction_date_already_formatted():
    """Mantém datas que já estão no formato dd/mm/aaaa."""

    result = format_transaction_date("01/09/2024")

    assert result == "01/09/2024"


def test_format_transaction_date_invalid():
    """Lança ValueError quando recebe uma data inválida."""

    with pytest.raises(ValueError):
        format_transaction_date("data-invalida")