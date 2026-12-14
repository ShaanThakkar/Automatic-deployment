# Your CI/CD roadmap (beginner guide)

The goal:

1. You push code to any branch → GitHub automatically runs the build and tests.
2. Merging into `main` is **blocked** unless those checks pass.
3. When code lands on `main` → it is deployed automatically.

Work through the steps in order. Each one ends with a "✅ You're done when…" check.

---

## Step 1 — Run it on your computer

You need **Python 3.10+** and **Git** installed. Unzip the project, open a terminal in the `sample-api` folder:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -v
```

Then start the API and play with it:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs, click **POST /todos → Try it out**, create a todo, then list them with **GET /todos**.

**Try breaking a test on purpose:** in `app/main.py` change `"ok"` to `"okay"` in the `/health` function and run `pytest` again. You'll see a red failure. Change it back. This is exactly what CI will catch for you later.

✅ You're done when `pytest` says `10 passed`.

---

## Step 2 — Put it on GitHub

1. Go to https://github.com/new, name it `sample-api`, leave it **empty** (no README, no .gitignore), click **Create repository**.
2. In your terminal, inside the `sample-api` folder:

```bash
git init
git add .
git commit -m "Initial commit: sample API with tests"
git branch -M main
git remote add origin https://github.com/<your-username>/sample-api.git
git push -u origin main
```

✅ You're done when you see your files on GitHub.

---

## Step 3 — Watch CI run (already set up!)

The file `.github/workflows/ci.yml` is a GitHub Actions workflow. Because it is in the repo, GitHub runs it automatically. It:

- runs on **every push to any branch** and on **every pull request into main**
- job **`test`**: installs Python, runs `ruff check .` (lint) and `pytest`
- job **`docker-build`**: builds the Docker image (only if tests passed)

Go to your repo → **Actions** tab. You should see a run for your first push. Click it to see each step's logs.

✅ You're done when the run shows a green check ✔.

---

## Step 4 — Protect `main` (block merges unless checks pass)

On GitHub: repo → **Settings → Rules → Rulesets → New ruleset → New branch ruleset**.

- **Ruleset name:** `protect-main`
- **Enforcement status:** Active
- **Target branches:** Add target → *Include default branch*
- Tick **Require a pull request before merging**
- Tick **Require status checks to pass** → **Add checks** → type and pick `test` and `docker-build`
  (they only show up after CI has run at least once, which is why Step 3 comes first)
- Tick **Block force pushes**
- Click **Create**

> Older layout: Settings → Branches → Add branch protection rule → `main` → "Require status checks to pass before merging". Same idea.

✅ You're done when the ruleset shows as Active.

---

## Step 5 — Try the real workflow (branch → PR → merge)

This is how you'll work from now on. Nobody pushes straight to `main`.

```bash
git checkout -b feature/add-version
```

Add a new endpoint to `app/main.py`:

```python
@app.get("/version")
def version():
    return {"version": app.version}
```

And a test in `tests/test_main.py`:

```python
def test_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": "1.0.0"}
```

```bash
pytest -v
git add .
git commit -m "Add /version endpoint"
git push -u origin feature/add-version
```

On GitHub click **Compare & pull request → Create pull request**. Watch the checks run at the bottom of the PR. When they're green, the **Merge** button turns on.

**Now see the block work:** make another branch, break a test on purpose, push it, open a PR. The checks go red and GitHub won't let you merge. 🎉 That's the safety net.

✅ You're done when you've merged one green PR and seen one red PR blocked.

---

## Step 6 — Deploy automatically when `main` changes

Easiest option for learning: **Render** (has a free tier, deploys from GitHub, uses our Dockerfile).

1. Sign up at https://render.com with your GitHub account.
2. **New → Web Service** → pick your `sample-api` repo.
3. **Language/Runtime:** Docker (it finds the `Dockerfile` automatically).
4. **Branch:** `main`. **Instance type:** Free.
5. **Health check path:** `/health`.
6. **Auto-Deploy:** choose **After CI Checks Pass**. This tells Render to wait for your GitHub Actions checks to go green before deploying.
7. Click **Create Web Service**. After a few minutes you get a URL like `https://sample-api-xxxx.onrender.com`. Open `/docs` on it.

Now the full loop is live: branch → PR → checks → merge → auto-deploy. 🚀

> Note: the free plan sleeps after a while without traffic, so the first request can take ~30–60 seconds. That's normal.

**Other options for later:** Railway or Fly.io (similar to Render), or push the Docker image to GitHub Container Registry and run it on AWS/GCP/Azure. Those give more control but take more setup, so leave them until the basics feel easy.

✅ You're done when merging a PR updates the live URL by itself.

---

## Step 7 — Extras once it all works

- **Status badge** in README: `![CI](https://github.com/<you>/sample-api/actions/workflows/ci.yml/badge.svg)`
- **Test coverage:** add `pytest-cov` and run `pytest --cov=app`
- **Test several Python versions** with a `matrix` in `ci.yml`
- **Dependabot** to keep packages up to date (Settings → Code security)
- **Staging vs production:** two Render services, one from a `develop` branch

---

## Cheat sheet: what each file does in CI/CD

| File | Role |
|------|------|
| `tests/test_main.py` | The checks that prove the code works |
| `requirements-dev.txt` | Tools CI needs (pytest, ruff) |
| `.github/workflows/ci.yml` | Tells GitHub *when* and *how* to build + test |
| `Dockerfile` | Recipe for packaging the app so it runs the same everywhere |
| Ruleset on `main` | The gate: no green checks, no merge |
| Render service | The deploy: new code on `main` goes live |
