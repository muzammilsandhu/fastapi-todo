from typing import Optional, List
from fastapi import FastAPI, HTTPException, status
from sqlmodel import SQLModel, Field, Session, create_engine, select

app = FastAPI(title="Todo API", version="1.0.0")

# ----------------------
# DB models & schemas
# ----------------------
class TodoBase(SQLModel):
    title: str = Field(min_length=1, max_length=120)
    done: bool = False
    notes: Optional[str] = Field(default=None, max_length=500)

class Todo(TodoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

class TodoCreate(TodoBase):
    pass

class TodoUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    done: Optional[bool] = None
    notes: Optional[str] = Field(default=None, max_length=500)

# ----------------------
# DB engine
# ----------------------
engine = create_engine("sqlite:///./todos.db", echo=False)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# Dependency-like helper
def get_session():
    with Session(engine) as session:
        yield session

# ----------------------
# Startup
# ----------------------
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# ----------------------
# Routes
# ----------------------
@app.get("/", tags=["Health"])
def root():
    return {"ok": True, "service": "Todo API"}

@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED, tags=["Todos"])
def create_todo(payload: TodoCreate):
    with Session(engine) as session:
        todo = Todo.from_orm(payload)
        session.add(todo)
        session.commit()
        session.refresh(todo)
        return todo

@app.get("/todos", response_model=List[Todo], tags=["Todos"])
def list_todos(q: Optional[str] = None, limit: int = 50, skip: int = 0):
    with Session(engine) as session:
        stmt = select(Todo)
        if q:
            stmt = stmt.where(Todo.title.contains(q))
        stmt = stmt.offset(skip).limit(min(limit, 100))
        return session.exec(stmt).all()

@app.get("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def get_todo(todo_id: int):
    with Session(engine) as session:
        todo = session.get(Todo, todo_id)
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo

@app.patch("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def update_todo(todo_id: int, payload: TodoUpdate):
    with Session(engine) as session:
        todo = session.get(Todo, todo_id)
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        update_data = payload.model_dump(exclude_unset=True)
        for k, v in update_data.items():
            setattr(todo, k, v)
        session.add(todo)
        session.commit()
        session.refresh(todo)
        return todo

@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Todos"])
def delete_todo(todo_id: int):
    with Session(engine) as session:
        todo = session.get(Todo, todo_id)
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        session.delete(todo)
        session.commit()
        return None
