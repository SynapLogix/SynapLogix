"""DEC-14: orders planned from stock, dated the day of the run and delivered within a window."""

from datetime import date, datetime

from synaplogix.models import Destination, Fleet, Order, OrderLine, Product

from app.optim.runs import Problem, from_stock, solve

DEPOT = Destination("D000", "Mataró", 41.5381, 2.4447)
MADRID = Destination("D026", "Madrid", 40.4168, -3.7038)


def class_like_problem(not_before: datetime) -> Problem:
    # As every class order: a product that takes 15 days to make and one that expires 8 days after the order,
    # so with the literal rule it expires before it is ready.
    products = {
        "P1": Product("P1", "Slow", 10.0, 15, 30),
        "P2": Product("P2", "Fresh", 5.0, 1, 7),
    }
    orders = [
        Order("1", date(2026, 11, 18), "C1", "D026", [OrderLine("P1", 100), OrderLine("P2", 50)]),
        Order("2", date(2026, 11, 18), "C2", "D026", [OrderLine("P1", 200), OrderLine("P2", 20)]),
    ]
    return Problem(
        orders, products, {"D000": DEPOT, "D026": MADRID}, Fleet(60_000, 70.0, 0.5, 9.0), 1, not_before
    )


def test_literal_rule_serves_none_of_the_class_like_orders():
    solution = solve(class_like_problem(datetime(2026, 12, 14, 19, 0)), "clarke_wright", 1)
    assert solution.routes == []
    assert set(solution.infeasible) == {"1", "2"}


def test_from_stock_dates_today_and_caps_the_window():
    now = datetime(2026, 12, 14, 19, 0)
    stock = from_stock(class_like_problem(now), now.date(), 8)
    assert {o.order_date for o in stock.orders} == {date(2026, 12, 14)}
    assert {p.manufacturing_days for p in stock.products.values()} == {0}
    # the window caps a long shelf life, and a shorter one still counts
    assert stock.products["P1"].shelf_life_days == 8
    assert stock.products["P2"].shelf_life_days == 7
    assert stock.products["P1"].sale_price == 10.0


def test_from_stock_serves_every_order_within_the_window():
    now = datetime(2026, 12, 14, 19, 0)
    solution = solve(from_stock(class_like_problem(now), now.date(), 8), "clarke_wright", 1)
    assert solution.infeasible == {}
    assert solution.validation_errors == []
    assert len(solution.routes) == 1  # both orders fit in one truck
    inst = solution.instance
    for order in ("1", "2"):
        assert inst.departure[order] == datetime(2026, 12, 15, 8, 0)
        assert inst.deadline[order] <= datetime(2026, 12, 22, 23, 59)
