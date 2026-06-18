from fastapi import FastAPI, BackgroundTasks
from mapper import run_mapping

app = FastAPI(title="Tourism OSRM Auto Mapper")

@app.get("/")
def health():
    return {"status": "running", "osrm": "http://localhost:5000"}

@app.post("/mapping/run")
def run_mapping_api(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_mapping)
    return {"message": "mapping started"}

@app.post("/mapping/run-sync")
def run_mapping_sync():
    inserted = run_mapping()
    return {"message": "completed", "inserted": inserted}
