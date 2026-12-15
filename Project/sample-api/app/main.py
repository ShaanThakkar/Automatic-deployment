"""A tiny To-Do API built with FastAPI.

Data is kept in memory (a Python dict), so it resets every time the app restarts.
That keeps the example simple: no database to set up.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Sample To-Do API", version="1.0.0")


class TodoIn(BaseModel):
    title: str
    done: bool = False


class Todo(TodoIn):
    id: int


# In-memory "database"
todos: dict[int, Todo] = {}
next_id = 1


def reset_db() -> None:
    """Clear all data. Used by the tests so each test starts fresh."""
    global next_id
    todos.clear()
    next_id = 1


@app.get("/")
def root():
    return {"message": "Hello from the Sample To-Do API!"}


@app.get("/health")
def health():
    """Simple health check. Deploy platforms ping this to see if the app is alive."""
    return {"status": "ok"}


@app.get("/todos", response_model=list[Todo])
def list_todos():
    return list(todos.values())


@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(item: TodoIn):
    global next_id
    if not item.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    todo = Todo(id=next_id, **item.model_dump())
    todos[next_id] = todo
    next_id += 1
    return todo


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todos[todo_id]


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, item: TodoIn):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo = Todo(id=todo_id, **item.model_dump())
    todos[todo_id] = todo
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    del todos[todo_id]

@app.get("/version")
def version():
    return {"version": "1.0.0"}