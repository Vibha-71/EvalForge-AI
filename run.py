"""Start EvalForge AI on the local machine."""
import os
from pathlib import Path

# Optional local .env file (no extra dependency needed).
env_file=Path(__file__).with_name(".env")
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key,value=line.split("=",1)
            os.environ.setdefault(key.strip(),value.strip().strip('"').strip("'"))

if __name__=="__main__":
    import uvicorn
    uvicorn.run("app.main:app",host="127.0.0.1",port=int(os.getenv("PORT","8000")),reload=False)
