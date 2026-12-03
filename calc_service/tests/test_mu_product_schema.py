"""Mu-plugin Product/Offer: структура, фильтры Yoast/WC и отсутствие захардкоженных цен."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

PHP = Path(__file__).resolve().parents[2] / "wp-mu-plugins" / "insain-product-schema.php"

REQUIRED_TOKENS = (
    "woocommerce_structured_data_product",
    "wpseo_schema_graph",
    "_insain_price_from",
    "_insain_price_to",
    "https://schema.org/PreOrder",
    "'priceCurrency' => 'RUB'",
    "'name' => 'Инсайн'",
    "#organization",
    "#product",
    "mainEntityOfPage",
    "AggregateOffer",
    "ezfc_form_id",
    "'description'",
)


def test_mu_product_schema_has_required_hooks_and_fields():
    assert PHP.is_file(), f"нет {PHP}"
    text = PHP.read_text(encoding="utf-8")
    missing = [token for token in REQUIRED_TOKENS if token not in text]
    assert not missing, "нет в PHP: " + ", ".join(missing)

    # Защита от случайного хардкода SKU/цен/контактов поставщиков
    folded = text.lower()
    for forbidden in ("prg", "dbp", "instagram", "wa.me", "+7", "ekb@insain.ru"):
        assert forbidden not in folded, f"запрещённая строка {forbidden!r} в PHP"


def test_mu_product_schema_syntax_if_local_php_exists():
    assert PHP.is_file()
    php_bin = shutil.which("php")
    if not php_bin:
        pytest.skip("локальный php не установлен (синтаксис проверяется на VDS)")
    res = subprocess.run([php_bin, "-l", str(PHP)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
