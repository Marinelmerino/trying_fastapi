from fastapi import FastAPI, HTTPException
from datetime import datetime
from database import get_connection, init_db
from schemas import TaskCreate, TaskUpdate, TaskResponse
from typing import List

app = FastAPI(title="Task Manager API")

# Initialize DB on startup
@app.on_event("startup")
def startup():
    init_db()

# Helper: fetch a task by ID or raise 404
def fetch_task(task_id: int):
    conn = get_connection()
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# ─────────────────────────────────────────────
# 1. POST /tasks — Create a task
# ─────────────────────────────────────────────
@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate):
    now = datetime.utcnow()
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, description, completed, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (task.title, task.description, False, now, now)
    )
    conn.commit()
    new_task = conn.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(new_task)

# ─────────────────────────────────────────────
# 2. GET /tasks — Get all tasks
# ─────────────────────────────────────────────
@app.get("/tasks", response_model=List[TaskResponse])
def get_all_tasks():
    conn = get_connection()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [dict(t) for t in tasks]

# ─────────────────────────────────────────────
# 7. GET /tasks/completed — MUST be above /{task_id}!
# ─────────────────────────────────────────────
@app.get("/tasks/completed", response_model=List[TaskResponse])
def get_completed_tasks():
    conn = get_connection()
    tasks = conn.execute("SELECT * FROM tasks WHERE completed = TRUE").fetchall()
    conn.close()
    return [dict(t) for t in tasks]

# ─────────────────────────────────────────────
# 3. GET /tasks/{task_id} — Get single task
# ─────────────────────────────────────────────
@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int):
    return dict(fetch_task(task_id))

# ─────────────────────────────────────────────
# 4. PUT /tasks/{task_id} — Update a task
# ─────────────────────────────────────────────
@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate):
    existing = fetch_task(task_id)
    now = datetime.utcnow()

    new_title       = task.title       if task.title is not None       else existing["title"]
    new_description = task.description if task.description is not None else existing["description"]
    new_completed   = task.completed   if task.completed is not None   else existing["completed"]

    conn = get_connection()
    conn.execute(
        "UPDATE tasks SET title=?, description=?, completed=?, updated_at=? WHERE id=?",
        (new_title, new_description, new_completed, now, task_id)
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return dict(updated)

# ─────────────────────────────────────────────
# 5. DELETE /tasks/{task_id} — Delete a task
# ─────────────────────────────────────────────
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    fetch_task(task_id)  # raises 404 if not found
    conn = get_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# 6. PATCH /tasks/{task_id}/completed — Mark as completed
# ─────────────────────────────────────────────
@app.patch("/tasks/{task_id}/completed", response_model=TaskResponse)
def mark_completed(task_id: int):
    fetch_task(task_id)
    now = datetime.utcnow()
    conn = get_connection()
    conn.execute(
        "UPDATE tasks SET completed=TRUE, updated_at=? WHERE id=?",
        (now, task_id)
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return dict(updated)
```

> ⚠️ **Important:** `GET /tasks/completed` must be defined **before** `GET /tasks/{task_id}`, otherwise FastAPI will try to interpret `"completed"` as a `task_id` integer and throw an error.

---

