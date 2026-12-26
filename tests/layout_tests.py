import pytest
from reportlab.lib.units import cm

from domdiv import config_options, db, main


def test_horizontal():
    # should be the default
    options = config_options.parse_opts([])
    assert options.orientation == "horizontal"
    options = config_options.clean_opts(options)
    main.calculate_layout(options)
    assert options.numDividersHorizontal == 2
    assert options.numDividersVertical == 3
    assert options.dividerWidth == 9.1 * cm
    assert options.labelHeight == 0.9 * cm
    assert options.dividerHeight == 5.9 * cm + options.labelHeight


def test_vertical():
    options = config_options.parse_opts(["--orientation", "vertical"])
    assert options.orientation == "vertical"
    options = config_options.clean_opts(options)
    main.calculate_layout(options)
    assert options.numDividersHorizontal == 3
    assert options.numDividersVertical == 2
    assert options.dividerWidth == 5.9 * cm
    assert options.labelHeight == 0.9 * cm
    assert options.dividerHeight == 9.1 * cm + options.labelHeight


def test_sleeved():
    options = config_options.parse_opts(["--size", "sleeved"])
    options = config_options.clean_opts(options)
    main.calculate_layout(options)
    assert options.dividerWidth == 9.4 * cm
    assert options.labelHeight == 0.9 * cm
    assert options.dividerHeight == 6.15 * cm + options.labelHeight


def test_cost():
    options = config_options.parse_opts([])
    options = config_options.clean_opts(options)
    assert options.cost == ["tab"]

    options = config_options.parse_opts(["--cost=tab"])
    options = config_options.clean_opts(options)
    assert options.cost == ["tab"]

    options = config_options.parse_opts(["--cost=body-top"])
    options = config_options.clean_opts(options)
    assert options.cost == ["body-top"]

    options = config_options.parse_opts(["--cost=hide"])
    options = config_options.clean_opts(options)
    assert options.cost == ["hide"]

    options = config_options.parse_opts(["--cost=tab", "--cost=body-top"])
    options = config_options.clean_opts(options)
    assert set(options.cost) == {"tab", "body-top"}


def test_set_icon():
    options = config_options.parse_opts([])
    options = config_options.clean_opts(options)
    assert options.set_icon == ["tab"]

    options = config_options.parse_opts(["--set-icon=tab"])
    options = config_options.clean_opts(options)
    assert options.set_icon == ["tab"]

    options = config_options.parse_opts(["--set-icon=body-top"])
    options = config_options.clean_opts(options)
    assert options.set_icon == ["body-top"]

    options = config_options.parse_opts(["--set-icon=hide"])
    options = config_options.clean_opts(options)
    assert options.set_icon == ["hide"]

    options = config_options.parse_opts(["--set-icon=tab", "--set-icon=body-top"])
    options = config_options.clean_opts(options)
    assert set(options.set_icon) == {"tab", "body-top"}


@pytest.mark.parametrize(
    "args, message",
    [
        (["--papersize", "gibberish"], "Invalid paper size"),
        (["--papersize", "21x-3"], "Invalid paper size"),
        (["--size", "foo"], "Invalid dimensions"),
        (["--size", "0x0"], "Invalid card size"),
        (["--minmargin", "1"], "Invalid dimensions"),
        (["--papersize", "2x2"], "don't fit on the page"),
    ],
)
def test_bad_sizes(args, message):
    options = config_options.clean_opts(config_options.parse_opts(args))
    with pytest.raises(ValueError, match=message):
        main.calculate_layout(options)


def test_huge_page_is_fast():
    # used to loop over every slot on the page, hanging for huge custom paper sizes
    options = config_options.parse_opts(["--papersize", "3000000x300000"])
    options = config_options.clean_opts(options)
    main.calculate_layout(options, db.read_card_data(options))


@pytest.mark.parametrize(
    "args",
    [
        ["--linewidth", "nan"],
        ["--front-offset=-inf"],
        ["--tabwidth", "inf"],
        ["--tabwidth", "0.1"],
    ],
)
def test_bad_floats_rejected(args):
    with pytest.raises(SystemExit):
        config_options.parse_opts(args)
