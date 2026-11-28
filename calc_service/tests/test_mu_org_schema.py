"""Mu-plugin Organization/LocalBusiness: ИНН и slug на месте, контакты городов не в PHP."""

from __future__ import annotations

from pathlib import Path

PHP = Path(__file__).resolve().parents[2] / "wp-mu-plugins" / "insain-org-schema.php"

INNS = ("6671350438", "7423023065")
SLUGS = ("ekaterinburg", "snezhinsk", "chelyabinsk", "perm", "tyumen")

# Подстроки, которых в файле быть не должно: пропажа ИНН или появление контакта роняет тест.
FORBIDDEN = (
    "помещ",
    "instagram",
    "wa.me",
    "whatsapp",
    "@insain.ru",
    "+7",
    "383-02-73",
    "610-57-67",
    "49998",
    "9226105767",
)


def test_mu_org_schema_has_inns_and_slugs_without_city_contacts():
    assert PHP.is_file(), f"нет {PHP}"
    text = PHP.read_text(encoding="utf-8")
    folded = text.lower()
    # Slug в кавычках: голый «perm» есть внутри get_permalink и не доказывает карту.
    missing = [item for item in INNS if f"'{item}'" not in text]
    missing += [slug for slug in SLUGS if f"'{slug}'" not in text]
    assert not missing, "нет в PHP: " + ", ".join(missing)
    found = [item for item in FORBIDDEN if item.lower() in folded]
    assert not found, "контакт захардкожен в PHP: " + ", ".join(found)
