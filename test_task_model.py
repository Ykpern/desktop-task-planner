from task_model import add, toggle
a = add([], 'Review code')
assert a == [{'title': 'Review code', 'done': False}]
assert toggle(a, 0)[0]['done'] and (not a[0]['done'])
print('Task planner tests passed')
