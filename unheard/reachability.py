"""Can this person actually get the outcome? Exact search over small service models.

A service lists alternative routes; a route is a set of things the person must have.
When nothing is reachable the answer is a blocker certificate: every smallest set of things
that, if provided, would open a route.
"""


def solve(services, has):
    has = set(has)
    open_routes, gaps = [], []
    for name, routes in services.items():
        for route in routes:
            missing = frozenset(route) - has
            (gaps if missing else open_routes).append((name, missing if missing else frozenset(route)))
    if open_routes:
        return {"reachable": True, "routes": [{"service": n, "needs": sorted(s)} for n, s in open_routes]}
    minimal = [(n, m) for n, m in gaps if not any(other < m for _, other in gaps)]
    unblock = sorted({(tuple(sorted(m)), n) for n, m in minimal})
    return {"reachable": False, "unblock": [{"provide": list(m), "opens": n} for m, n in unblock]}


GRIEVANCE = {
    "online portal": [{"internet", "literacy", "otp_phone"}],
    "bank branch": [{"can_travel", "id_document"}],
    "phone line": [{"phone", "speaks_english_or_hindi"}],
    "assisted service centre": [{"can_travel", "fee_money"}],
}
