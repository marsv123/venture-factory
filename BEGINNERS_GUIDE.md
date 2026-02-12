# Venture Factory V2.5.9 — Absolute Beginner's Guide

This guide assumes you have **never used a terminal before**. Every single step is explained in detail.

---

## Table of Contents

1. [What You Need Before Starting](#what-you-need)
2. [Part 1: Opening the Terminal](#part-1)
3. [Part 2: Checking if Python is Installed](#part-2)
4. [Part 3: Installing Python (if needed)](#part-3)
5. [Part 4: Downloading the Package](#part-4)
6. [Part 5: Extracting the Package](#part-5)
7. [Part 6: Creating a Virtual Environment](#part-6)
8. [Part 7: Installing Dependencies](#part-7)
9. [Part 8: Getting Your API Keys](#part-8)
10. [Part 9: Setting Up Your API Keys](#part-9)
11. [Part 10: Running the App](#part-10)
12. [Part 11: Using the App](#part-11)
13. [Part 12: Stopping the App](#part-12)
14. [Part 13: Running Again Tomorrow](#part-13)
15. [Common Problems and Solutions](#problems)

---

<a name="what-you-need"></a>
## What You Need Before Starting

### Your Computer
- **macOS** (MacBook, iMac, Mac Mini), OR
- **Windows 10/11**, OR
- **Linux** (Ubuntu, etc.)

### Internet Connection
- Needed to download packages and call AI APIs

### Money for API Calls
- Minimum ~€5 for testing
- Full pipeline run costs ~€7-10

### Time
- First-time setup: 30-45 minutes
- Future runs: 2 minutes to start

---

<a name="part-1"></a>
## Part 1: Opening the Terminal

The terminal is a text-based way to control your computer. Instead of clicking icons, you type commands.

### On macOS

**Method 1: Spotlight Search**
1. Press `Cmd + Space` (hold Command key, tap Space)
2. A search bar appears in the middle of your screen
3. Type: `terminal`
4. Press `Enter`

**Method 2: Finder**
1. Click the Finder icon in your dock (the smiling face)
2. Click "Applications" in the left sidebar
3. Open the "Utilities" folder
4. Double-click "Terminal"

**What you'll see:**
A window with a white or black background and text like:
```
yourname@MacBook ~ %
```
This is called the "prompt" — it's waiting for you to type something.

---

### On Windows

**Method 1: Search**
1. Click the Start button (Windows icon, bottom-left)
2. Type: `cmd`
3. Click "Command Prompt" in the results

**Method 2: Run Dialog**
1. Press `Win + R` (hold Windows key, tap R)
2. Type: `cmd`
3. Press `Enter`

**What you'll see:**
A black window with text like:
```
C:\Users\YourName>
```

**Better Option: PowerShell**
1. Right-click the Start button
2. Click "Windows PowerShell"

---

### On Linux (Ubuntu)

1. Press `Ctrl + Alt + T`

OR

1. Click "Activities" (top-left)
2. Type: `terminal`
3. Click the Terminal icon

---

<a name="part-2"></a>
## Part 2: Checking if Python is Installed

Now that your terminal is open, let's check if Python is already installed.

### What to Type

Type this exactly (then press Enter):

```
python3 --version
```

**Note:** Type it exactly as shown. The `--` is two dashes, not one.

### What You Might See

**Good result (Python is installed):**
```
Python 3.11.5
```
or any version starting with 3.10, 3.11, 3.12, etc.

→ **Skip to [Part 4](#part-4)**

**Bad result (Python is not installed):**
```
command not found: python3
```
or
```
'python3' is not recognized as an internal or external command
```

→ **Continue to [Part 3](#part-3)** to install Python

---

### Windows Users: Also Try This

On Windows, try:
```
python --version
```
(without the "3")

If this shows Python 3.10+, you're good.

---

<a name="part-3"></a>
## Part 3: Installing Python (if needed)

### On macOS

**Option A: Using Homebrew (Recommended)**

First, check if Homebrew is installed:
```
brew --version
```

If you see a version number, Homebrew is installed. Run:
```
brew install python@3.11
```

If Homebrew is NOT installed, install it first:
```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

This will:
1. Ask for your Mac password (you won't see characters as you type — that's normal)
2. Take 5-10 minutes to install
3. Show instructions at the end — follow them

Then install Python:
```
brew install python@3.11
```

**Option B: Direct Download**
1. Open Safari
2. Go to: https://www.python.org/downloads/
3. Click the big yellow "Download Python 3.x.x" button
4. Open the downloaded .pkg file
5. Follow the installer (click Continue, Agree, Install)
6. Enter your Mac password when asked
7. Close the installer when done

---

### On Windows

1. Open your web browser (Chrome, Edge, Firefox)
2. Go to: https://www.python.org/downloads/
3. Click the big yellow "Download Python 3.x.x" button
4. Open the downloaded file (python-3.x.x-amd64.exe)

**CRITICAL STEP:**
5. On the first installer screen, CHECK THE BOX that says:
   ☑️ "Add Python 3.x to PATH"
   
   This box is at the BOTTOM of the window. If you miss this, nothing will work.

6. Click "Install Now"
7. Wait for installation (1-2 minutes)
8. Click "Close" when done

**After installing, close your terminal and open a new one** (so it recognizes Python).

---

### On Linux (Ubuntu/Debian)

```
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

When asked for your password, type it (you won't see characters — that's normal).

When asked "Do you want to continue? [Y/n]", type `Y` and press Enter.

---

### Verify Installation

Open a NEW terminal window and type:
```
python3 --version
```

You should see:
```
Python 3.11.x
```

If yes, continue to the next part!

---

<a name="part-4"></a>
## Part 4: Downloading the Package

You need to download the Venture Factory zip file from Claude.

### Step 1: Find Your Downloads Folder

The file will be saved to your Downloads folder:
- **macOS:** `/Users/YourName/Downloads/`
- **Windows:** `C:\Users\YourName\Downloads\`
- **Linux:** `/home/yourname/Downloads/`

### Step 2: Download the File

Click this link in Claude's interface:
[venture_factory_v259_final.zip](computer:///mnt/user-data/outputs/venture_factory_v259_final.zip)

Or click the download icon next to the file in Claude's response.

### Step 3: Verify the Download

Check your Downloads folder. You should see:
```
venture_factory_v259_final.zip
```

---

<a name="part-5"></a>
## Part 5: Extracting the Package

### Step 1: Navigate to Downloads Folder

In your terminal, type:

**macOS/Linux:**
```
cd ~/Downloads
```

**Windows:**
```
cd C:\Users\YourName\Downloads
```
(Replace "YourName" with your actual Windows username)

**What does `cd` mean?**
`cd` stands for "change directory" — it's like double-clicking a folder.

### Step 2: Check the File is There

**macOS/Linux:**
```
ls
```

**Windows:**
```
dir
```

You should see `venture_factory_v259_final.zip` in the list.

### Step 3: Extract the Zip File

**macOS/Linux:**
```
unzip venture_factory_v259_final.zip
```

**Windows:**
```
tar -xf venture_factory_v259_final.zip
```

Or on Windows, you can:
1. Open File Explorer
2. Go to Downloads
3. Right-click the zip file
4. Click "Extract All..."
5. Click "Extract"

### Step 4: Enter the Folder

```
cd venture_factory_v259
```

### Step 5: Verify You're in the Right Place

**macOS/Linux:**
```
ls
```

**Windows:**
```
dir
```

You should see these files:
```
app.py
requirements.txt
.env.example
README.md
src/
```

If you see these, you're in the right place!

---

<a name="part-6"></a>
## Part 6: Creating a Virtual Environment

A virtual environment is like a clean room for your project. It keeps all the packages separate from other Python projects.

### Step 1: Create the Virtual Environment

**macOS/Linux:**
```
python3 -m venv venv
```

**Windows:**
```
python -m venv venv
```

**What this does:**
- `python3 -m venv` = "Python, create a virtual environment"
- `venv` = name of the folder to create (we're calling it "venv")

This takes 10-30 seconds. You won't see much output — that's normal.

### Step 2: Verify It Was Created

**macOS/Linux:**
```
ls
```

**Windows:**
```
dir
```

You should now see a new folder called `venv`:
```
app.py
requirements.txt
.env.example
README.md
src/
venv/        <-- NEW!
```

### Step 3: Activate the Virtual Environment

**macOS/Linux:**
```
source venv/bin/activate
```

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
.\venv\Scripts\Activate.ps1
```

**If PowerShell gives an error about "execution policy":**
```
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try the activate command again.

### Step 4: Verify Activation

Look at your terminal prompt. It should now start with `(venv)`:

**Before:**
```
yourname@MacBook venture_factory_v259 %
```

**After:**
```
(venv) yourname@MacBook venture_factory_v259 %
```

The `(venv)` at the beginning means the virtual environment is active.

**⚠️ IMPORTANT:** The virtual environment must be active (showing `(venv)`) for the next steps to work!

---

<a name="part-7"></a>
## Part 7: Installing Dependencies

Now we install all the packages the app needs.

### Step 1: Make Sure You're in the Right Folder

```
pwd
```

This should show something ending in `venture_factory_v259`.

### Step 2: Make Sure Virtual Environment is Active

Check that your prompt starts with `(venv)`.

If not, activate it again:
```
source venv/bin/activate    # macOS/Linux
venv\Scripts\activate        # Windows
```

### Step 3: Install the Packages

```
pip install -r requirements.txt
```

**What this does:**
- `pip` = Python's package installer
- `install` = "please install packages"
- `-r requirements.txt` = "read the list from this file"

**What you'll see:**
A LOT of text scrolling by. Things like:
```
Collecting streamlit>=1.28.0
  Downloading streamlit-1.29.0-py2.py3-none-any.whl (8.4 MB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 8.4/8.4 MB 12.3 MB/s eta 0:00:00
Collecting anthropic>=0.18.0
...
```

This takes 2-5 minutes. Wait until you see your prompt again.

### Step 4: Verify Installation

When it's done, you should see your prompt again:
```
(venv) yourname@MacBook venture_factory_v259 %
```

No error messages at the end = success!

**If you see red error text:**
- Read the error message
- Common fix: Make sure virtual environment is active
- Try running the install command again

---

<a name="part-8"></a>
## Part 8: Getting Your API Keys

You need API keys to access the AI services. Think of them like passwords that let your app talk to Claude, Grok, etc.

### Required: Anthropic API Key (Claude)

This is the only REQUIRED key. Without it, nothing works.

**Step 1:** Open your browser and go to:
```
https://console.anthropic.com
```

**Step 2:** Create an account or sign in
- Click "Sign Up" if you don't have an account
- Enter your email
- Verify your email
- Set a password

**Step 3:** Add payment method
- Go to Settings → Billing
- Add a credit card
- You'll only be charged for what you use

**Step 4:** Get your API key
- Go to Settings → API Keys
- Click "Create Key"
- Give it a name like "Venture Factory"
- Click "Create Key"
- **IMPORTANT:** Copy the key NOW. It starts with `sk-ant-api03-`
- You can only see this key ONCE. Save it somewhere safe!

**Step 5:** Save the key somewhere temporarily
- Open a text file (Notes on Mac, Notepad on Windows)
- Paste the key there
- You'll need it in the next section

---

### Recommended: Perplexity API Key (Web Search)

This enables web search during debates. Highly recommended.

**Step 1:** Go to:
```
https://www.perplexity.ai
```

**Step 2:** Create an account or sign in

**Step 3:** Go to API settings:
```
https://www.perplexity.ai/settings/api
```

**Step 4:** Generate an API key
- Click "Generate"
- Copy the key (starts with `pplx-`)
- Save it in your text file

---

### Optional: xAI API Key (Grok)

Enables Grok cross-check. Adds a different AI's perspective.

**Step 1:** Go to:
```
https://console.x.ai
```

**Step 2:** Create an account (may need X/Twitter account)

**Step 3:** Get API key
- Go to API Keys section
- Create new key
- Copy it (starts with `xai-`)
- Save it in your text file

---

### Optional: Google API Key (Gemini)

Enables Gemini cross-check. Adds Google's AI perspective.

**Step 1:** Go to:
```
https://aistudio.google.com/app/apikey
```

**Step 2:** Sign in with your Google account

**Step 3:** Create API key
- Click "Create API Key"
- Select a project (or create one)
- Copy the key (starts with `AIza`)
- Save it in your text file

---

### Summary of Your Keys

You should now have (in your text file):
```
Anthropic: sk-ant-api03-xxxxxxxxxxxx  (REQUIRED)
Perplexity: pplx-xxxxxxxxxxxx         (Recommended)
xAI: xai-xxxxxxxxxxxx                 (Optional)
Google: AIzaxxxxxxxxxxxx              (Optional)
```

---

<a name="part-9"></a>
## Part 9: Setting Up Your API Keys

Now we put the API keys into a configuration file.

### Step 1: Create the Configuration File

Make sure you're in the venture_factory_v259 folder and venv is active.

**macOS/Linux:**
```
cp .env.example .env
```

**Windows:**
```
copy .env.example .env
```

This creates a copy of the example file called `.env` (the actual config file).

### Step 2: Open the File for Editing

**macOS (using TextEdit):**
```
open -e .env
```

**macOS (using nano in terminal):**
```
nano .env
```

**Windows (using Notepad):**
```
notepad .env
```

**Linux:**
```
nano .env
```

### Step 3: Edit the File

You'll see something like:
```
# REQUIRED
ANTHROPIC_API_KEY=sk-ant-...

# RECOMMENDED
PERPLEXITY_API_KEY=pplx-...

# OPTIONAL
XAI_API_KEY=xai-...
GOOGLE_API_KEY=AIza...
```

**Replace the placeholder text with your actual keys:**

Before:
```
ANTHROPIC_API_KEY=sk-ant-...
```

After:
```
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```

**⚠️ IMPORTANT:**
- No spaces around the `=` sign
- No quotes around the key
- Make sure you paste the COMPLETE key

### Step 4: Save the File

**If using TextEdit/Notepad:**
- Press `Cmd + S` (Mac) or `Ctrl + S` (Windows)
- Close the window

**If using nano:**
- Press `Ctrl + O` (that's the letter O, not zero)
- Press `Enter` to confirm the filename
- Press `Ctrl + X` to exit

### Step 5: Verify Your Config

**macOS/Linux:**
```
cat .env
```

**Windows:**
```
type .env
```

You should see your keys (the first few characters at least). Make sure:
- ANTHROPIC_API_KEY has a value
- No typos or extra spaces

---

<a name="part-10"></a>
## Part 10: Running the App

The moment of truth!

### Step 1: Make Sure Everything is Ready

Checklist:
- [ ] You're in the `venture_factory_v259` folder
- [ ] Virtual environment is active (prompt shows `(venv)`)
- [ ] Dependencies are installed (pip install was successful)
- [ ] `.env` file has your Anthropic API key

### Step 2: Start the App

```
streamlit run app.py
```

### Step 3: What You'll See

The terminal will show:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.xxx:8501
```

### Step 4: Open in Browser

Your browser should open automatically with the app.

**If it doesn't open automatically:**
1. Open your browser (Chrome, Firefox, Safari, Edge)
2. Go to: `http://localhost:8501`

### Step 5: You Should See

A webpage with:
- Title: "🏭 Venture Factory"
- Subtitle: "V2.5.9 — Final Polish"
- Sidebar with mode selection
- Main area with instructions

**🎉 Congratulations! The app is running!**

---

<a name="part-11"></a>
## Part 11: Using the App

### First Test Run

Let's do a quick test to make sure everything works.

**Step 1: Select Mode**
- In the sidebar, select "🔍 Evaluate Mode"
- This is simpler for testing

**Step 2: Fill Founder Profile**
- Technical skills: `Python, web development`
- Budget: `€20,000`
- Time available: `Full-time`
- Team: `Solo founder`
- Click "Save Profile" or similar button

**Step 3: Add a Test Idea**

Paste this test idea:
```
Name: InvoiceBot
Description: Automatic invoice generation for freelancers
Target Customer: Freelance developers and designers
Problem: Freelancers spend 2-3 hours per month creating and sending invoices manually
Solution: Connect to time tracking tools, auto-generate professional invoices, send via email
```

**Step 4: Run the Pipeline**
- Click the button to start evaluation
- Watch as it progresses through stages

**Step 5: Monitor Progress**
- You'll see progress bars and status messages
- Each stage takes 10-60 seconds
- The debate stage takes longest (3-5 minutes per idea)

**Step 6: Review Results**
- Final scores and verdicts
- Key risks and opportunities
- Recommended next steps

### Cost for Test Run
- Single idea evaluation: ~€1-2
- Check the cost display in the app

---

<a name="part-12"></a>
## Part 12: Stopping the App

When you're done using the app:

### Step 1: Stop the Server

Go back to your terminal window (where you ran `streamlit run app.py`).

Press:
```
Ctrl + C
```

(Hold Control key, press C)

You'll see:
```
Stopping...
```

And then your prompt returns:
```
(venv) yourname@MacBook venture_factory_v259 %
```

### Step 2: Deactivate Virtual Environment (Optional)

If you're done for the day:
```
deactivate
```

Your prompt will no longer show `(venv)`.

### Step 3: Close the Terminal (Optional)

Just close the terminal window, or type:
```
exit
```

---

<a name="part-13"></a>
## Part 13: Running Again Tomorrow

When you want to use the app again:

### Step 1: Open Terminal

See [Part 1](#part-1) for how to open terminal.

### Step 2: Navigate to the Folder

**macOS/Linux:**
```
cd ~/Downloads/venture_factory_v259
```

**Windows:**
```
cd C:\Users\YourName\Downloads\venture_factory_v259
```

### Step 3: Activate Virtual Environment

**macOS/Linux:**
```
source venv/bin/activate
```

**Windows:**
```
venv\Scripts\activate
```

### Step 4: Run the App

```
streamlit run app.py
```

### Step 5: Use the App

Open browser to http://localhost:8501 if it doesn't open automatically.

---

<a name="problems"></a>
## Common Problems and Solutions

### Problem: "python3: command not found"

**Cause:** Python is not installed or not in your PATH.

**Solution:**
1. Install Python (see [Part 3](#part-3))
2. On Windows, reinstall and CHECK "Add to PATH"
3. Close terminal and open a new one

---

### Problem: "No module named 'streamlit'"

**Cause:** Virtual environment not active or packages not installed.

**Solution:**
1. Make sure you see `(venv)` in your prompt
2. If not, activate it:
   ```
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate      # Windows
   ```
3. Install packages again:
   ```
   pip install -r requirements.txt
   ```

---

### Problem: "ANTHROPIC_API_KEY not found" or "Invalid API Key"

**Cause:** API key not set or incorrect.

**Solution:**
1. Check your .env file exists:
   ```
   cat .env      # macOS/Linux
   type .env     # Windows
   ```
2. Make sure ANTHROPIC_API_KEY has your full key
3. No extra spaces or quotes around the key
4. Key should start with `sk-ant-api03-`

---

### Problem: "Address already in use" or "Port 8501 is in use"

**Cause:** Another app (or previous run) is using that port.

**Solution:**
Use a different port:
```
streamlit run app.py --server.port 8502
```
Then open http://localhost:8502

---

### Problem: Nothing happens when I type a command

**Cause:** You might have pasted invisible characters or have a stuck process.

**Solution:**
1. Press `Ctrl + C` to cancel any running process
2. Type the command manually instead of pasting
3. Make sure you press Enter after the command

---

### Problem: "Permission denied"

**Cause:** You don't have permission to run or write files.

**Solution (macOS/Linux):**
```
chmod +x venv/bin/activate
```

**Solution (Windows):**
Run PowerShell as Administrator (right-click → Run as Administrator)

---

### Problem: The browser shows a blank page

**Cause:** App crashed or didn't start properly.

**Solution:**
1. Check the terminal for error messages (red text)
2. Stop the app (`Ctrl + C`)
3. Check your .env file is correct
4. Start again: `streamlit run app.py`

---

### Problem: "Rate limit exceeded" or API errors

**Cause:** You've used too many API calls too quickly.

**Solution:**
1. Wait a few minutes and try again
2. Check your API provider dashboard for usage limits
3. Add credits/upgrade your plan if needed

---

### Problem: Very slow or timeouts

**Cause:** Slow internet or overloaded API servers.

**Solution:**
1. Check your internet connection
2. Try with fewer ideas
3. Try again later

---

## Still Stuck?

If you're still having problems:

1. **Copy the exact error message** from your terminal
2. **Note which step you're on**
3. **Describe what you expected vs what happened**

Then you can search for the error or ask for help with these details.

---

## Quick Reference Card

Save this for later:

```
# Navigate to folder
cd ~/Downloads/venture_factory_v259

# Activate virtual environment
source venv/bin/activate     # macOS/Linux
venv\Scripts\activate         # Windows

# Run the app
streamlit run app.py

# Stop the app
Ctrl + C

# Deactivate when done
deactivate
```

---

**You did it! Welcome to Venture Factory! 🚀**
