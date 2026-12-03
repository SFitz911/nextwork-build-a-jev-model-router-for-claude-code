import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import router
def test_routine_vs_reasoning():
    assert router.route("Rename the variable tmp to total in cart.py and fix the typo in the docstring")["path"] == "routine"
    assert router.route("Explain why this cart total can go negative and design a fix that handles every edge case")["path"] == "reasoning"
def test_gates():
    assert router.route("fix it")["gate"].startswith("blocked: too vague")
    assert "consequential" in router.route("Delete the old orders table in production and migrate the rest")["gate"]
    assert router.route("Summarise the three functions in cart.py in one line each")["gate"] == "accepted"
