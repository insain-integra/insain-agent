"""scripts/check_faq_and_facts.py и черновик site/pages/faq.html."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_faq_and_facts.py"
DRAFT = ROOT / "site" / "pages" / "faq.html"

_spec = importlib.util.spec_from_file_location("check_faq_and_facts", SCRIPT)
assert _spec is not None and _spec.loader is not None
check_faq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_faq)

EXPECTED_QUESTIONS = [
    "Как оформить заказ?",
    "Как связаться с офисом в Екатеринбурге?",
    "Как связаться с офисом в Снежинске?",
    "Как заказать из Челябинска, Перми и Тюмени?",
    "Какой график работы?",
    "Какие реквизиты указывать по Екатеринбургу?",
    "Какие реквизиты у ООО «Инсайн»?",
    "С какого года работает компания?",
    "Сколько клиентов, заказов и изделий?",
    "Что можно заказать?",
    "Где производство и склад?",
    "Как оплатить заказ?",
    "Как доставляете и есть ли самовывоз?",
    "Есть ли на сайте калькулятор стоимости?",
    "Какой минимальный тираж?",
    "Есть ли образцы и скидки постоянным клиентам?",
    "Как сообщить об ошибке на сайте?",
    "Где компания в соцсетях?",
    "Работаете ли с юрлицами и рекламными агентствами?",
    "Как вернуть товар?",
]


def _load_questions() -> list[dict]:
    text = DRAFT.read_text(encoding="utf-8")
    questions, error = check_faq.parse_faq_block(text)
    assert error is None, error
    assert questions is not None
    return questions


def _draft_from(questions: list[dict]) -> str:
    payload = json.dumps({"questions": questions}, ensure_ascii=False)
    return f"<!-- wp:yoast/faq-block {payload} -->\n<!-- /wp:yoast/faq-block -->\n"


def _side(item: dict) -> str:
    return f"{item.get('jsonQuestion', '')}\n{item.get('jsonAnswer', '')}"


def test_check_draft_cli_ok(capsys):
    assert check_faq.main(["--check-draft", str(DRAFT)]) == 0
    assert "ok draft (20 questions)" in capsys.readouterr().out


def test_draft_covers_confirmed_facts():
    questions = _load_questions()
    assert [item["jsonQuestion"] for item in questions] == EXPECTED_QUESTIONS
    text = DRAFT.read_text(encoding="utf-8")
    assert check_faq.check_draft_text(text) is None

    order = _side(questions[0])
    social = _side(questions[17])
    for blob in (order, social):
        assert "https://vk.com/insain_ru" in blob
        assert "https://t.me/insainbot" in blob
    ekb = _side(questions[1]).casefold()
    assert "офис 1" in ekb
    assert "+7 (343) 383-02-73" in _side(questions[1])
    assert "ekb@insain.ru" in ekb
    assert "помещ" not in ekb

    print_req = _side(questions[5])
    assert "ИНСАЙН-ПРИНТ" in print_req
    assert "https://insain.ru/rekvizity/" in print_req
    assert check_faq.OFFICE1_RE.search(print_req) is None
    # Полную таблицу (ИНН, счета, юрадрес, ЭДО) в вопросе 6 не требуем:
    # ответ называет компанию и ссылку на /rekvizity/.
    assert "6671350438" not in print_req
    assert "ПОМЕЩ" not in print_req.upper()

    other = _side(questions[6])
    assert "ИНСАЙН" in other
    assert "Снежинск" in other
    assert "https://insain.ru/rekvizity/" in other

    years = _side(questions[7])
    assert "2008" in years
    assert "18 лет" in years
    assert "14 лет" in years
    assert "10 лет" in years

    counters = _side(questions[8])
    assert "9100" in counters
    assert "36 000" in counters
    assert "6200" in counters

    assert "https://insain.ru/payment/" in _side(questions[11])
    assert "https://insain.ru/shipment/" in _side(questions[12])
    assert "Ошибка на сайте?" in _side(questions[16])

    assert "требования к макету" not in text.casefold()
    assert "whatsapp" not in text.casefold()
    assert "instagram" not in text.casefold()
    assert "info@insain.ru" not in text.casefold()
    assert "173-63-16" not in text
    assert "99%" not in text
    assert "contacts/all" not in text
    assert "без улицы" not in text.casefold()
    assert "офиса с улицей нет" not in text.casefold()
    assert "работают онлайн" not in text.casefold()
    assert "принимаются онлайн" in _side(questions[0])
    assert "принимаются онлайн" in _side(questions[3])
    schedule = _side(questions[4])
    assert "9:00" in schedule and "18:00" in schedule
    assert "Челябинск" not in schedule

    visible = text.split("-->", 1)[1]
    # Подпись — слово; первая буква заглавная, если ссылка начинает фразу.
    link_labels = {
        "https://vk.com/insain_ru": "ВКонтакте",
        "https://t.me/insainbot": "Telegram",
        "https://insain.ru/rekvizity/": "Реквизиты",
        "https://insain.ru/payment/": "Оплата",
        "https://insain.ru/shipment/": "Доставка и самовывоз",
        "https://insain.ru/category/vse-kalkulyatory/": "калькуляторы",
        "https://insain.ru/usloviya-vozvrata-tovara/": "Условия возврата",
    }
    for item in questions:
        answer = item["jsonAnswer"]
        assert item["answer"] == [answer]
        assert item["question"] == [item["jsonQuestion"]]
        assert answer in visible
    for url, label in link_labels.items():
        needle = f'<a href="{url}">{label}</a>'
        assert any(needle in item["jsonAnswer"] for item in questions)
        assert needle in visible
        assert f'<a href="{url}">{url}</a>' not in text
    assert "ВКонтакте —" not in text
    assert "ВКонтакте <a" not in text
    assert "Telegram —" not in text
    assert "Telegram <a" not in text


def test_draft_rejects_nineteen_questions():
    questions = _load_questions()[:-1]
    reason = check_faq.check_draft_text(_draft_from(questions))
    assert reason is not None
    assert "20" in reason


def test_draft_rejects_question_17():
    questions = _load_questions()
    questions[0] = copy.deepcopy(questions[0])
    questions[0]["jsonQuestion"] = "Какие требования к макету?"
    questions[0]["question"] = ["Какие требования к макету?"]
    reason = check_faq.check_draft_text(_draft_from(questions))
    assert reason is not None
    assert "макет" in reason


def test_draft_rejects_audit_threshold():
    questions = _load_questions()
    questions[11] = copy.deepcopy(questions[11])
    questions[11]["jsonAnswer"] += " Порог 50 000 / 750 ₽."
    questions[11]["answer"] = [questions[11]["jsonAnswer"]]
    reason = check_faq.check_draft_text(_draft_from(questions))
    assert reason is not None
    assert "50 000" in reason


def test_draft_rejects_office_in_question_6_and_premises_in_question_2():
    office = _load_questions()
    office[5] = copy.deepcopy(office[5])
    office[5]["jsonAnswer"] += " Фактический офис 1."
    office[5]["answer"] = [office[5]["jsonAnswer"]]
    reason = check_faq.check_draft_text(_draft_from(office))
    assert reason is not None
    assert "офис 1" in reason

    premises = _load_questions()
    premises[1] = copy.deepcopy(premises[1])
    premises[1]["jsonAnswer"] += " Юридический адрес: помещ. 8."
    premises[1]["answer"] = [premises[1]["jsonAnswer"]]
    reason = check_faq.check_draft_text(_draft_from(premises))
    assert reason is not None
    assert "помещ" in reason


def test_draft_rejects_lorem_whatsapp_and_instagram():
    lorem = _load_questions()
    lorem[0] = copy.deepcopy(lorem[0])
    lorem[0]["jsonAnswer"] += " Lorem ipsum"
    assert "Lorem" in (check_faq.check_draft_text(_draft_from(lorem)) or "")

    messenger = _load_questions()
    messenger[0] = copy.deepcopy(messenger[0])
    messenger[0]["jsonAnswer"] += " WhatsApp https://wa.me/79226105767 и Instagram"
    reason = check_faq.check_draft_text(_draft_from(messenger))
    assert reason is not None
    assert "WhatsApp" in reason
    assert "Instagram" in reason


def test_home_and_about_reject_old_years_and_percent():
    good_home = "<html><body><p>Работаем с 2008 года: 18 лет полиграфии и 14 лет вывескам.</p></body></html>"
    assert check_faq.check_home(good_home) is None
    old_years = good_home.replace("18 лет", "11 лет")
    reason = check_faq.check_home(old_years)
    assert reason is not None
    assert "11 лет" in reason

    good_about = good_home.replace(
        "</p>",
        " 9100 клиентов, 36 000 заказов, 6200 тыс. ед.</p>",
    )
    assert check_faq.check_about(good_about) is None
    with_percent = good_about.replace("</p>", " 99% отзывов.</p>")
    reason = check_faq.check_about(with_percent)
    assert reason is not None
    assert "99%" in reason

    linked = good_home.replace(
        "<p>",
        '<p><a href="/category/print/kalendari/nastolnye-kalendari-2020-2021/">календарь</a> ',
    )
    reason = check_faq.check_home(linked)
    assert reason is not None
    assert "nastolnye-kalendari-2020-2021" in reason
    assert check_faq.check_removed_category(404) is None
    assert "404" in (check_faq.check_removed_category(200) or "")


def test_about_reads_counter_numbers_from_data_counter_value():
    """До анимации Porto в тексте счётчика «0», число лежит в data-counter-value."""
    years = "<p>Работаем с 2008 года: 18 лет полиграфии и 14 лет вывескам.</p>"
    counters = (
        '<strong class="stats-number" data-counter-value="9100">0</strong>'
        '<strong class="stats-number" data-counter-value="36000">0</strong>'
        '<strong class="stats-number" data-counter-value="6200">0</strong>'
    )
    page = f"<html><body>{years}{counters}</body></html>"
    assert check_faq.check_about(page) is None

    visible_only = (
        "<html><body><p>Работаем с 2008 года: 18 лет полиграфии и 14 лет вывескам. "
        "9100 клиентов, 36 000 заказов, 6200 тыс. ед.</p></body></html>"
    )
    assert check_faq.check_about(visible_only) is None

    stale = years.replace(
        "</p>",
        " На конец 2019 года: 11 лет, 7 лет, 99%, 3900, 22000 и 3781.</p>",
    )
    reason = check_faq.check_about(f"<html><body>{stale}{counters}</body></html>")
    assert reason is not None
    for needle in ("11 лет", "7 лет", "99%", "конец 2019", "3900", "22000", "3781"):
        assert needle in reason

    hidden_old = counters.replace('data-counter-value="6200"', 'data-counter-value="3781"')
    hidden = check_faq.check_about(f"<html><body>{years}{hidden_old}</body></html>")
    assert hidden is not None
    assert "3781" in hidden
    assert "6200" in hidden


def test_contacts_all_rejects_old_phone():
    good = "<p>+7 (343) 383-02-73</p><a href=\"mailto:ekb@insain.ru\">ekb@insain.ru</a>"
    assert check_faq.check_contacts_all(good) is None
    old = good + "<p>+7 904 173-63-16, info@insain.ru. Офис действует в формате онлайн.</p>"
    reason = check_faq.check_contacts_all(old)
    assert reason is not None
    assert "173-63-16" in reason
    assert "info@insain.ru" in reason
    assert "онлайн" in reason


def _faq_html(
    count: int = 20,
    *,
    answer: str = "Короткий ответ.",
    names: list[str] | None = None,
    h1: int = 1,
    robots: str = "index, follow",
    extra: str = "",
) -> str:
    entities = []
    for index in range(count):
        name = names[index] if names else f"Вопрос {index + 1}?"
        entities.append(
            {
                "@type": "Question",
                "name": name,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
        )
    graph = {
        "@context": "https://schema.org",
        "@graph": [{"@type": "FAQPage", "mainEntity": entities}],
    }
    headings = "".join("<h1>Вопросы и ответы</h1>" for _ in range(h1))
    payload = json.dumps(graph, ensure_ascii=False)
    return (
        f'<html><head><meta name="robots" content="{robots}"></head><body>{headings}{extra}'
        f'<script type="application/ld+json">{payload}</script></body></html>'
    )


def test_faq_page_accepts_twenty_questions_and_rejects_gaps():
    assert check_faq.check_faq_page(_faq_html()) is None

    short = check_faq.check_faq_page(_faq_html(19))
    assert short is not None
    assert "20" in short

    names = [f"Вопрос {index}?" for index in range(1, 21)]
    names[0] = "Какие требования к макету?"
    maket = check_faq.check_faq_page(_faq_html(names=names))
    assert maket is not None
    assert "макет" in maket

    money = check_faq.check_faq_page(_faq_html(answer="Доставка от 50 000 / 750 ₽."))
    assert money is not None
    assert "50 000" in money

    lorem = check_faq.check_faq_page(_faq_html(extra="<p>Lorem ipsum dolor</p>"))
    assert lorem is not None
    assert "Lorem" in lorem

    curabitur = check_faq.check_faq_page(_faq_html(extra="<p>Curabitur aliquet</p>"))
    assert curabitur is not None
    assert "Curabitur" in curabitur

    hidden = check_faq.check_faq_page(_faq_html(robots="noindex, follow"))
    assert hidden is not None
    assert "noindex" in hidden

    headings = check_faq.check_faq_page(_faq_html(h1=2))
    assert headings is not None
    assert "h1" in headings

    empty = _faq_html().replace('"text": "Короткий ответ."', '"text": ""')
    assert "acceptedAnswer" in (check_faq.check_faq_page(empty) or "")


def _yoast_graph_html(
    count: int = 20,
    *,
    answer: str = "Короткий ответ.",
    names: list[str] | None = None,
    footer: str = "",
) -> str:
    """Граф Yoast: `FAQPage.mainEntity` — ссылки `{"@id"}`, Question лежат в `@graph`."""
    refs = []
    nodes: list[dict] = []
    for index in range(count):
        qid = f"https://insain.ru/faq/#faq-question-{index + 1}"
        name = names[index] if names else f"Вопрос {index + 1}?"
        refs.append({"@id": qid})
        nodes.append(
            {
                "@type": "Question",
                "@id": qid,
                "name": name,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
        )
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": ["WebPage", "FAQPage"],
                "@id": "https://insain.ru/faq/#webpage",
                "mainEntity": refs,
            },
            *nodes,
        ],
    }
    payload = json.dumps(graph, ensure_ascii=False)
    return (
        '<html><head><meta name="robots" content="index, follow"></head>'
        "<body><h1>Вопросы и ответы</h1>"
        f"{footer}"
        f'<script type="application/ld+json">{payload}</script>'
        "</body></html>"
    )


def test_faq_page_counts_yoast_graph_id_refs():
    """Без разворота `@id` здесь 0 Question, страница не проходит."""
    html = _yoast_graph_html()
    pieces, error = check_faq.parse_ld(html)
    assert error is None
    questions, faq_error = check_faq.faq_questions(pieces)
    assert faq_error is None
    assert len(questions) == 20
    assert all(answer.strip() for _name, answer in questions)
    assert check_faq.check_faq_page(html) is None

    names = [f"Вопрос {index}?" for index in range(1, 21)]
    names[16] = "Какие требования к макету?"
    reason = check_faq.check_faq_page(_yoast_graph_html(names=names))
    assert reason is not None
    assert "макет" in reason
    assert "Question" not in reason


def test_faq_page_ignores_maket_phrase_outside_faq():
    """Ссылка подвала «Требования к макетам» — не вопрос 17. Фраза в блоке FAQ — отказ."""
    footer = (
        '<footer><div id="widget_text-8" class="widget widget_text">'
        '<a href="https://insain.ru/trebovaniya-k-maketam/">Требования к макетам</a>'
        "</div></footer>"
    )
    assert check_faq.check_faq_page(_faq_html(extra=footer)) is None
    assert check_faq.check_faq_page(_yoast_graph_html(footer=footer)) is None

    block = (
        '<div class="schema-faq wp-block-yoast-faq-block">'
        "<p>Какие требования к макету?</p></div>"
    )
    reason = check_faq.check_faq_page(_faq_html(extra=block))
    assert reason is not None
    assert "макет" in reason

    section = (
        '<div class="schema-faq-section" id="faq-question-1">'
        "<p>Какие требования к макету?</p></div>"
    )
    reason = check_faq.check_faq_page(_faq_html(extra=section))
    assert reason is not None
    assert "макет" in reason
