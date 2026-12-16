import re

import product_availability_labels
import support

ALLOWED_LABELS = {"Beta", "Early access", "Planned"}


def test_every_configured_label_uses_an_allowed_value():
    assert set(product_availability_labels.PRODUCT_AVAILABILITY_LABEL_BY_NAME.values()) <= ALLOWED_LABELS


def test_labelled_product_renders_a_chip():
    markup = product_availability_labels.availability_chip_markup("Chatticus")
    assert markup == '<span class="availability-chip">Early access</span>'


def test_generally_available_product_renders_nothing():
    assert product_availability_labels.availability_chip_markup("Kanbus") == ""


def test_the_chips_reach_the_projected_pages_next_to_the_right_names():
    page = support.project_fixture().page("/ai-solutions/")
    chatticus = re.search(r'class="product__name">Chatticus.*?</h3>', page, re.S).group(0)
    kanbus = re.search(r'class="product__name">Kanbus.*?</h3>', page, re.S)
    assert '<span class="availability-chip">Early access</span>' in chatticus
    cyclotron = re.search(r'class="product__name">Cyclotron.*?</h3>', page, re.S).group(0)
    assert '<span class="availability-chip">Early access</span>' in cyclotron
    assert kanbus is None or "availability-chip" not in kanbus.group(0)


def test_the_footer_carries_no_availability_chips_so_each_site_does_its_own_hedging():
    from anthus_dom import _footer_html
    assert "availability-chip" not in _footer_html()


def test_the_footer_lists_the_solutions_in_the_agreed_order():
    from anthus_dom import _footer_html
    footer = _footer_html()
    positions = [footer.index(f">{name}") for name in ("Papyrus", "Cyclotron", "Chatticus", "Babulus")]
    assert positions == sorted(positions)


def test_the_engage_page_labels_the_product_links_it_lists():
    page = support.project_fixture().page("/engage/")
    icon = r"(?:<svg[^>]*>.*?</svg>)?"   # a link that leaves the site ends with the external-link icon
    assert re.search(rf'<a href="https://p.apyr.us">Papyrus{icon}</a>\s*<span class="availability-chip">Early access</span>', page, re.S)
    assert re.search(rf'<a href="https://primus.anth.us">Primus{icon}</a>\s*<span class="availability-chip">Early access</span>', page, re.S)
    assert re.search(rf'Cyclotron{icon}</a>\s*<span class="availability-chip">Early access</span>', page, re.S)


def test_the_home_and_platform_pages_label_the_solution_cards():
    projection = support.project_fixture()
    for path in ("/", "/ai-solutions/", "/platform/"):
        page = projection.page(path)
        for name in ("Chatticus", "Cyclotron"):
            card = re.search(rf'class="product__name">{name}.*?</h3>', page, re.S).group(0)
            assert 'availability-chip">Early access' in card, (path, name)


def test_every_place_the_chip_is_rendered_uses_the_one_helper():
    import pathlib
    web = pathlib.Path(support.WEB)
    markup = '<span class="availability-chip"'
    offenders = [p.name for p in web.glob("*.py") if markup in p.read_text() and p.name != "product_availability_labels.py"]
    assert offenders == []


def test_cyclotron_is_early_access_because_the_hosted_lab_is_invite_only():
    assert product_availability_labels.availability_label_for("Cyclotron") == "Early access"


def test_removing_a_label_is_a_one_line_config_change_that_clears_every_page_placement(monkeypatch):
    labels = dict(product_availability_labels.PRODUCT_AVAILABILITY_LABEL_BY_NAME)
    del labels["Cyclotron"]
    monkeypatch.setattr(product_availability_labels, "PRODUCT_AVAILABILITY_LABEL_BY_NAME", labels)
    assert product_availability_labels.availability_chip_markup("Cyclotron") == ""
    assert product_availability_labels.availability_chip_markup("Primus") != ""
