"""Event-sourced task audit with invalid transition handling and completion history."""

from dataclasses import dataclass

@dataclass
class Task:
    title: str
    created_at: int
    completed_at: int | None = None

def replay(events):
    tasks, journal = [], []
    for seq, event in enumerate(events):
        action = event["action"]
        if action == "add":
            title = event["title"].strip()
            if not title:
                raise ValueError("Empty task")
            tasks.append(Task(title, seq))
        elif action == "toggle":
            index = event["index"]
            if not 0 <= index < len(tasks):
                raise ValueError("Unknown task")
            task = tasks[index]
            task.completed_at = seq if task.completed_at is None else None
        else:
            raise ValueError("Unsupported action")
        journal.append({"sequence": seq, "completed": sum(t.completed_at is not None for t in tasks)})
    return tasks, journal

def analyze(data):
    tasks, journal = replay(data["events"])
    durations = [t.completed_at - t.created_at for t in tasks if t.completed_at is not None]
    return {"journal": journal, "open": [t.title for t in tasks if t.completed_at is None],
            "completed": len(durations), "mean_completion_steps": sum(durations)/len(durations) if durations else None}
