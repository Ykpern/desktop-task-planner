"""Process task creation and completion events, categorize the final work state and calculate progress without launching the GUI."""
from task_model import add, toggle

def base_run(data):
    tasks = []
    timeline = []
    for event in data['events']:
        action = event['action']
        if action == 'add':
            tasks = add(tasks, event['title'])
        elif action == 'toggle':
            i = event['index']
            if not 0 <= i < len(tasks):
                raise ValueError('Task index out of range')
            tasks = toggle(tasks, i)
        else:
            raise ValueError('Unknown action')
        timeline.append({'event': action, 'total': len(tasks), 'done': sum((t['done'] for t in tasks))})
    return {'tasks': tasks, 'timeline': timeline, 'completion': sum((t['done'] for t in tasks)) / max(1, len(tasks))}


from completion_journal import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
