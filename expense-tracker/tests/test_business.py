from business.budgets import calculate_budget_status


def test_calculate_budget_status_returns_list():
    result = calculate_budget_status()
    assert isinstance(result, list)
