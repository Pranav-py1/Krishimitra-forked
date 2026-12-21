"""Launch the API or worker with the database URL supplied by the host."""
import os
import subprocess
import sys

env = os.environ.copy()
url = env.get("DATABASE_URL", "")
if url.startswith("postgres://"):
    url = "postgresql+psycopg://" + url[len("postgres://"):]
elif url.startswith("postgresql://"):
    url = "postgresql+psycopg://" + url[len("postgresql://"):]
if url:
    env["DATABASE_URL"] = url

if len(sys.argv) > 1 and sys.argv[1] == "worker":
    os.execvpe(sys.executable, [sys.executable, "-m", "app.worker"], env)

subprocess.run(["alembic", "upgrade", "head"], env=env, check=True)
subprocess.run([sys.executable, "-m", "app.seed"], env=env, check=True)
os.execvpe(sys.executable, [sys.executable, "-m", "uvicorn", "app.main:app",
                           "--host", "0.0.0.0", "--port", env.get("PORT", "8000")], env)
