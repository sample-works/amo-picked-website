# Automated Blogger API v3 Setup Guide (Amo Picked Photography)

**Zero `pip install` needed!** `blogger_autopost.py` uses Python's built-in standard library only, so it runs directly with `python` even when Windows Application Control blocks `pip.exe`.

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

## 2. Preview, Publish & Auto-Schedule Posts (No `pip` Required)

### Preview the Schedule (Safe Dry Run)
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --dry-run
```

### Publish Posts 1–2 Now & Auto-Schedule Posts 3–5 Every 3 Days
On the first run, a Google sign-in tab opens in your browser to authorize Blogger access and save `automation/token.json`:
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --publish-all --interval-days 3 --hour 7
```

### Check Status of All Posts on Blogger
```powershell
python "C:\Users\Mohamed-Rifky\.gemini\antigravity\scratch\amo-picked-photography\automation\blogger_autopost.py" --list
```
