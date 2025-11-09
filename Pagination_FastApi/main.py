from fastapi import FastAPI, Query, Depends
import sqlite3


app = FastAPI()


def get_db_connection():
    conn = sqlite3.connect("Chinook_Sqlite.sqlite")
    return conn


@app.get("/health")
def get_health():
    return {"message": "Healthy"}


@app.get("/items")
def get_items(
    page: int = Query(default=1, gt=0), pageSize: int = Query(default=10, gt=0), db = Depends(get_db_connection)
 ):
    limit = pageSize
    offset = (page - 1) * pageSize
    
    res = db.execute(f"SELECT * FROM Album LIMIT {limit} OFFSET {offset}")
    data = res.fetchall()
    print("data is ",data)
    return {"data" : data}
 