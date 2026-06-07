# This file exists to catch the command `uvicorn main:app --reload` 
# when it is run from the root directory instead of the backend directory.
from backend.main import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
