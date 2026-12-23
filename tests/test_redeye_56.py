import pytest

from arrow import arrow, locales


@pytest.fixture(autouse=True)
def restore_default_locale():
    original = arrow.Arrow._default_locale
    yield
    arrow.Arrow._default_locale = original


@pytest.fixture
def now():
    return arrow.Arrow(2013, 1, 1, 12)


class TestSetLocaleDefault:
    def test_initial_default_is_english(self, now):
        earlier = now.shift(hours=-2)

        assert now.format("MMMM") == "January"
        assert earlier.humanize(now) == "2 hours ago"
        assert now.dehumanize("2 hours ago") == earlier

    @pytest.mark.parametrize("name", ["fr", "FR_fr"])
    def test_returns_locale(self, name):
        result = arrow.Arrow.set_locale_default(name)

        assert isinstance(result, locales.FrenchLocale)

    @pytest.mark.parametrize("name", ["fr", "FR_fr"])
    def test_default_is_used(self, now, name):
        arrow.Arrow.set_locale_default(name)
        earlier = now.shift(hours=-2)

        assert now.format("MMMM") == "janvier"
        assert earlier.humanize(now) == "il y a 2 heures"
        assert now.dehumanize("il y a 2 heures") == earlier

    def test_explicit_locale_overrides_default(self, now):
        arrow.Arrow.set_locale_default("fr")
        earlier = now.shift(hours=-2)

        assert now.format("MMMM", locale="en-us") == "January"
        assert earlier.humanize(now, locale="en-us") == "2 hours ago"
        assert now.dehumanize("2 hours ago", locale="en-us") == earlier

    def test_set_on_subclass_applies_to_arrow(self, now):
        class CustomArrow(arrow.Arrow):
            pass

        CustomArrow.set_locale_default("fr")

        assert now.format("MMMM") == "janvier"
        assert CustomArrow(2013, 1, 1).format("MMMM") == "janvier"

    def test_unsupported_locale_keeps_default(self, now):
        arrow.Arrow.set_locale_default("fr")

        with pytest.raises(ValueError, match="Unsupported locale 'not-a-locale'"):
            arrow.Arrow.set_locale_default("not_a_locale")

        assert now.format("MMMM") == "janvier"

    def test_dehumanize_unsupported_default(self, now):
        # Korean can be formatted, but dehumanize does not support it.
        arrow.Arrow.set_locale_default("ko")

        with pytest.raises(ValueError, match="does not currently support the ko"):
            now.dehumanize("2 hours ago")
