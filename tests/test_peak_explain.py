from samples.validation import peak_explain as pe

ROWS = [["other-search", "Philips", "external", 100], ["other-empty", "Philips", "external", 50],
        ["List_of_brands", "Philips", "link", 30], ["Philips", "Signify", "link", 40], ["Sony", "Philips", "link", 9]]


def test_rows_are_kept_when_the_page_is_on_either_side():
    lines = ["Philips\tA\tlink\t12\n", "B\tPhilips\tlink\t11\n", "A\tB\tlink\t99\n", "broken\n"]
    assert pe.page_rows(lines) == [["Philips", "A", "link", 12], ["B", "Philips", "link", 11]]


def test_a_route_needs_half_of_the_increase():
    after = {"search engines": 200, "no recorded source": 1000, "links from articles": 39}
    assert pe.main_route(pe.routes(ROWS), after)[0] == "no recorded source"
    assert pe.main_route({}, {"search engines": 4, "no recorded source": 3, "other": 3})[0] == "mixed"


def test_linked_pages_leave_out_outside_sources_and_controls():
    assert pe.neighbours(ROWS) == ["Signify", "List_of_brands"]


def test_spread_needs_a_third_of_linked_pages_and_quiet_controls():
    quiet, loud = {"a": 1.0, "b": 1.1, "c": 1.0}, {"a": 2.0, "b": 2.0, "c": 1.0}
    assert pe.spread({"x": 2.0, "y": 1.0, "z": None}, quiet) == "shared with linked pages"
    assert pe.spread({"x": 2.0, "y": 1.0, "z": 1.0, "w": 1.0}, quiet) == "the article rose alone"
    assert pe.spread({"x": 2.0}, loud) == "the whole field rose"


def test_ratio_compares_medians():
    views = {"2018-08-01": 10, "2018-08-02": 10, "2018-08-03": 30}
    assert pe.ratio(views, "2018-08-03", "2018-08-03") == 3 and pe.ratio(views, "2018-08-01", "2018-08-02") is None
