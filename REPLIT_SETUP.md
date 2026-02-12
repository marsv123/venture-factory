# Venture Factory — Replit Setup Guide

## Step-by-Step Instructions (with screenshots description)

---

## Step 1: Create Replit Account

1. Go to **https://replit.com**
2. Click **Sign Up** (top right)
3. Sign up with Google, GitHub, or email
4. Verify your email if required

---

## Step 2: Create New Repl

1. Once logged in, click the blue **+ Create Repl** button (top left corner)
2. In the popup:
   - **Template:** Select **Python**
   - **Title:** Type `venture-factory`
   - **Privacy:** If you have paid plan, select "Private". Free = Public.
3. Click **Create Repl**

---

## Step 3: Delete Default Files

Replit creates a `main.py` file. Delete it:

1. In the left sidebar (Files panel), right-click on `main.py`
2. Click **Delete**
3. Confirm deletion

---

## Step 4: Upload Project Files

1. In the left sidebar, click the **three dots ⋮** next to "Files"
2. Click **Upload file**
3. Select ALL files from the `venture_factory_v259_replit` folder:
   - `.replit`
   - `replit.nix`
   - `pyproject.toml`
   - `app.py`
   - `requirements.txt`
   - `.env.example`
   - `README.md`
   - And the entire `src` folder

**Alternative: Upload as ZIP**
1. Click **Upload file**
2. Select the entire zip file
3. Then extract it (right-click → Extract)

---

## Step 5: Add Your API Keys (IMPORTANT!)

This is where you add your secret API keys securely.

1. In the left sidebar, click **Tools**
2. Click **Secrets** (has a 🔒 lock icon)
3. Click **+ New Secret**
4. Add your Anthropic key:
   - **Key:** `ANTHROPIC_API_KEY`
   - **Value:** `sk-ant-api03-your-actual-key-here`
   - Click **Add Secret**

5. (Optional) Add more keys the same way:
   - **Key:** `PERPLEXITY_API_KEY` → **Value:** `pplx-your-key`
   - **Key:** `XAI_API_KEY` → **Value:** `xai-your-key`
   - **Key:** `GOOGLE_API_KEY` → **Value:** `AIza-your-key`

**Note:** Secrets are encrypted and hidden. They won't appear in your code or be visible to others.

---

## Step 6: Run the App

1. Click the big green **▶ Run** button at the top
2. Wait 2-3 minutes for first run (installing packages)
3. You'll see logs in the Console panel
4. A **Webview** panel will open showing your app

---

## Step 7: Get Your App URL

Once running, you'll see a URL like:
```
https://venture-factory.yourusername.repl.co
```

This is your app! You can:
- Use it in the Webview panel
- Open it in a new browser tab
- Share the link (if public)

---

## Troubleshooting

### "No module named 'streamlit'"
The packages didn't install. Click **Stop** then **Run** again.

### "ANTHROPIC_API_KEY not found"
Your secret isn't set correctly. Go to Tools → Secrets and verify:
- The key name is exactly `ANTHROPIC_API_KEY` (all caps, underscores)
- The value has no extra spaces

### App shows error page
Check the **Console** tab for error messages. Common issues:
- Invalid API key
- Missing secrets
- Typo in secret name

### "Port 5000 already in use"
Click **Stop**, wait 5 seconds, click **Run** again.

### Slow loading
First run is slow (installing packages). Subsequent runs are faster.

---

## File Structure on Replit

After upload, your Replit should look like this:

```
venture-factory/
├── .replit              ← Tells Replit how to run
├── replit.nix           ← Tells Replit which Python version
├── pyproject.toml       ← Project metadata
├── app.py               ← Main Streamlit app
├── requirements.txt     ← Python packages
└── src/
    ├── __init__.py
    ├── config.py
    └── agents/
        ├── __init__.py
        └── swarm.py
```

---

## Privacy Note

| Replit Plan | Your Code | Your Secrets |
|-------------|-----------|--------------|
| **Free** | PUBLIC (anyone can see) | Private (encrypted) |
| **Paid ($7/mo)** | Private | Private |

Your API keys are always private. Your code/ideas are public on free tier.

If privacy matters, consider:
- Paying $7/mo for private Repls
- Using generic idea names during testing
- Running locally instead

---

## Stopping the App

1. Click the red **■ Stop** button
2. The app will shut down
3. Your Repl stays saved

---

## Running Again Later

1. Go to https://replit.com
2. Click on your `venture-factory` Repl
3. Click **▶ Run**

Your secrets and code are saved.

---

## Cost

- **Replit:** Free (public) or $7/mo (private)
- **API calls:** ~€7-10 per full pipeline run

---

You're ready! 🚀
