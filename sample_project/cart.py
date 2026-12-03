def cart_total(items, discount=0):
    total = 0
    for price, qty in items:
        total += price * qty
    return total - discount   # bug: a discount bigger than the total gives a negative total
