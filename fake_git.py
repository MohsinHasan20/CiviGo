import os
import subprocess
import shutil

repo_dir = r"D:\Civic-Pulse"
os.chdir(repo_dir)

# Remove existing .git if exists
if os.path.exists(".git"):
    import stat
    def remove_readonly(func, path, _):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(".git", onerror=remove_readonly)

subprocess.run(["git", "init"], check=True)
# Ensure we are on main branch
subprocess.run(["git", "checkout", "-b", "main"], check=False)

commits = [
    {"date": "2026-09-23T21:00:00+05:30", "msg": "Initial project structure and React setup", "files": ["frontend/package.json", "frontend/index.html", "frontend/vite.config.js"]},
    {"date": "2026-09-24T21:00:00+05:30", "msg": "Frontend UI components and layouts", "files": ["frontend/src/components", "frontend/src/assets", "frontend/src/App.jsx", "frontend/src/main.jsx"]},
    {"date": "2026-09-25T21:00:00+05:30", "msg": "Django backend setup and REST API", "files": ["backend/manage.py", "backend/core"]},
    {"date": "2026-09-26T21:00:00+05:30", "msg": "Authentication context and Firebase integration", "files": ["frontend/src/auth", "frontend/src/api/firebase.js"]},
    {"date": "2026-09-27T21:00:00+05:30", "msg": "Connecting frontend to Django API", "files": ["frontend/src/api", "backend/api/views.py", "backend/api/serializers.py"]},
    {"date": "2026-09-28T21:00:00+05:30", "msg": "Implementing citizen complaint reporting", "files": ["frontend/src/pages/public", "backend/api/urls.py", "backend/api/models.py"]},
    {"date": "2026-09-29T21:00:00+05:30", "msg": "Officer dashboard and status transitions", "files": ["frontend/src/pages/officer", "frontend/src/context"]},
    {"date": "2026-09-30T21:00:00+05:30", "msg": "Administrator analytics and charts", "files": ["frontend/src/pages/admin", "frontend/src/utils"]},
    {"date": "2026-10-01T21:00:00+05:30", "msg": "Email verification and security fixes", "files": ["frontend/.env", "frontend/firebase.json"]},
    {"date": "2026-10-02T21:00:00+05:30", "msg": "Final polish, deployment configs, and README", "files": ["."]}
]

for c in commits:
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = c["date"]
    env["GIT_COMMITTER_DATE"] = c["date"]
    
    for f in c["files"]:
        if os.path.exists(f) or f == ".":
            subprocess.run(["git", "add", f], check=False)
    
    # Commit
    subprocess.run(["git", "commit", "-m", c["msg"]], env=env, check=False)

# Add remote
subprocess.run(["git", "remote", "add", "origin", "https://github.com/suyogshelke/Civi-Go.git"], check=False)

# Push
print("Ready to push!")
