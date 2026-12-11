# Automated Blogger API v3 Setup Guide (Amo Picked Photography)

Follow these steps once (~5 minutes) so `blogger_autopost.py` can publish and schedule posts directly to `https://amopickedarugambay.blogspot.com/` using the official **Google Blogger API v3**.

---

## 1. Create OAuth Credentials in Google Cloud Console
1. Open **Google Cloud Console** (`https://console.cloud.google.com/`) signed in with the **same Google account** that owns your Blogger site.
2. Create a new project (e.g., `amo-picked-blogger`).
3. Go to **APIs & Services → Library**, search for **Blogger API v3**, and click **Enable**.
4. Go to **APIs & Services → OAuth consent screen**:
   - Choose **External** → click **Create**.
   - Fill App name (`Amo Picked Autoposter`) and your email.
   - Under **Test users**, add your **own Gmail address** (the Blogger owner account) and save.
5. Go to **APIs & Services → Credentials → + Create Credentials → OAuth client ID**:
   - Application type: **Desktop app**
   - Name: `Amo Picked Desktop`
   - Click **Create → Download JSON**.
6. Rename the downloaded file to **`client_secrets.json`** and move it into:
   `C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\client_secrets.json`

*(Note: `.gitignore` ignores `client_secrets.json` and `token.json` so your credentials are never pushed to GitHub.)*

---

## 2. Install Python Dependencies
```powershell
pip install -r "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\requirements.txt"
```

---

## 3. Preview, Publish & Auto-Schedule Posts

### Preview the Schedule (Safe Dry Run)
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --dry-run
```

### Publish Posts 1–2 Now & Auto-Schedule Posts 3–5 Every 3 Days
On the first run, a Google sign-in tab will open once in your browser to authorize Blogger access and save `automation/token.json`:
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --publish-all --interval-days 3 --hour 7
```

### Check Status of All Posts on Blogger
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --list
```

### Publish or Schedule One Specific New Post Later
```powershell
# Publish immediately
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --post "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\blog-posts\01-surf-photography-arugam-bay.html"

# Or schedule for a specific Sri Lanka time (+05:30)
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --post "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\blog-posts\03-kumana-yala-safari-photography.html" --schedule "2026-12-18T07:00:00+05:30"
```

---

## 4. Optional: Windows Task Scheduler (Hands-Free Weekly Runs)
Once `token.json` exists, whenever you drop new `.html` files into `blog-posts/`, you can schedule Windows Task Scheduler to run:
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --publish-all --interval-days 7 --hour 7
```
Because the script automatically checks existing Blogger post titles (`live`, `scheduled`, and `draft`), re-running it never duplicates already-published posts.
