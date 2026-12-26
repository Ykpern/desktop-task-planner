import json
from pathlib import Path

def add(tasks, title):
    if not title.strip():
        raise ValueError('Task title required')
    return tasks + [{'title': title.strip(), 'done': False}]

def toggle(tasks, index):
    return [dict(t, done=not t['done']) if i == index else t for i, t in enumerate(tasks)]

def run():
    import tkinter as tk
    path = Path.home() / '.engineering-task-planner.json'
    tasks = json.loads(path.read_text()) if path.exists() else []
    root = tk.Tk()
    root.title('Task planner')
    root.geometry('540x430')
    entry = tk.Entry(root)
    entry.pack(fill='x')
    listing = tk.Listbox(root)
    listing.pack(fill='both', expand=True)

    def refresh():
        path.write_text(json.dumps(tasks))
        listing.delete(0, 'end')
        for t in tasks:
            listing.insert('end', ('[x] ' if t['done'] else '[ ] ') + t['title'])

    def create():
        nonlocal tasks
        if entry.get().strip():
            tasks = add(tasks, entry.get())
            entry.delete(0, 'end')
            refresh()

    def complete():
        nonlocal tasks
        if listing.curselection():
            tasks = toggle(tasks, listing.curselection()[0])
            refresh()
    tk.Button(root, text='Add task', command=create).pack()
    tk.Button(root, text='Toggle completed', command=complete).pack()
    refresh()
    root.mainloop()
if __name__ == '__main__':
    run()
