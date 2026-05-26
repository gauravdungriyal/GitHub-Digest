# 🤖 GitHub Activity Digest Bot

A beautiful, automated Python tool that fetches recent public GitHub activity for a user, aggregates it into an elegant daily summary digest, sends it as a premium-designed responsive HTML email, and maintains an SQLite execution log to prevent duplicate notifications.

---

## ✨ Features

- **🚀 Live Tracking**: Fetches commits, pull requests, issues opened, and repositories starred in the last 24 hours.
- **🎨 Gorgeous HTML Email**: Designed with premium typography, harmonized colors, structured activity tables, and a visually engaging stats dashboard (Commits, PRs, Issues, Stars).
- **🔒 Duplicate Send Prevention**: Connects to a local SQLite database (`digest.db`) to log successful deliveries and prevent double-sending on the same day.
- **🔐 Configurable Authentications**: Supports optional GitHub Personal Access Tokens (PAT) for increased rate limits (up to 5,000 requests/hour vs 60 requests/hour).
- **🕒 Dual CLI Modes**: Run immediately (`run` command) or spin up a highly optimized scheduler that loops daily (`schedule` command at 8:00 AM).

---

## 📁 Repository Structure

```
d:\Git-Hub-Daily-Digest\
├── src/
│   ├── github_client.py   # Handles GitHub API interactions and retrieves user events
│   ├── digest_builder.py  # Parses raw GitHub events into structured, daily summaries
│   ├── email_sender.py    # Generates beautifully formatted HTML email and sends via AWS SES
│   ├── database.py        # Manages SQLite storage schema and duplicate checks
│   └── scheduler.py       # Configures and triggers daily schedule loop
├── templates/
│   └── email_template.html # Responsive, premium dark/glassmorphic HTML email template
├── .env.example           # Example configuration templates for setup
├── .env                   # Local configuration values (ignored by git)
├── requirements.txt       # Necessary Python libraries
├── main.py                # Primary CLI entryway orchestrator
└── README.md              # Documentation and operational instructions
```

---

## 🛠️ Setup Instructions

### 1. Prerequisites
- **Python 3.11+** installed on your system.
- An active AWS account with Simple Email Service (SES) configured, including verified sender (`EMAIL_FROM`) and recipient (`EMAIL_TO`) email addresses.
- AWS credentials with `ses:SendRawEmail` permissions configured in your environment (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`).

### 2. Installation
Clone the repository (or navigate to your project workspace directory) and install dependencies:
```bash
# Navigate to project root
cd d:\Git-Hub-Daily-Digest

# Create a virtual environment (optional but recommended)
python -m venv venv
# Activate on Windows:
venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

---

## ⚙️ Environment Configuration Guide

To enable credentials, email sending, and rate limits, copy the provided environment template:
```bash
copy .env.example .env
```
Open `.env` in your text editor and fill in the details:

| Configuration Variable | Required | Description |
|---|---|---|
| `GITHUB_USERNAME` | **Yes** | The GitHub username whose activity you want to track (e.g., `octocat`). |
| `GITHUB_TOKEN` | *No* | GitHub Personal Access Token (PAT). Highly recommended to avoid unauthenticated API rate limits. |
| `AWS_REGION` | *No* | The AWS region where SES is configured (e.g., `us-east-1`). |
| `AWS_ACCESS_KEY_ID` | **Yes** | The AWS Access Key ID for your AWS account/IAM user. |
| `AWS_SECRET_ACCESS_KEY` | **Yes** | The AWS Secret Access Key for your AWS account/IAM user. |
| `EMAIL_FROM` | **Yes** | The verified sender's email address shown in inbox headers. |
| `EMAIL_TO` | **Yes** | The destination inbox email address where the digest is delivered (must be verified if in SES sandbox). |

> [!TIP]
> **AWS SES Sandbox:** If your AWS SES account is in the sandbox environment, you must verify both the sender (`EMAIL_FROM`) and recipient (`EMAIL_TO`) email addresses in the AWS SES console prior to running the bot.

---

## 🕹️ How to Use

The bot features a neat Command Line Interface with two distinct command operations:

### 1. Run Instantly
Fetch the last 24 hours of GitHub activity, compose the HTML digest, record it in SQLite, and send the email immediately:
```bash
python main.py run
```
*If a digest has already been processed today for that user, the bot will log a duplicate check bypass and exit without sending a duplicate mail.*

### 2. Start the Daily Scheduler
Launch a background scheduler loop that remains active and triggers the execution daily at **8:00 AM** local time:
```bash
python main.py schedule
```

---

## 📊 Database Schema Design

The SQLite registry is written to the root database file `digest.db`. The `digests` table acts as our transaction ledger:

```sql
CREATE TABLE IF NOT EXISTS digests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    date TEXT NOT NULL,          -- Format: YYYY-MM-DD
    activity_json TEXT NOT NULL, -- Full JSON payload of activities for historical record
    email_sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(username, date)       -- Prevents sending multiple digests per day
);
```

---

## 📧 Sample Email Screenshot Description

When the bot successfully compiles and delivers the digest, the email renders a modern, responsive layout that matches high-end productivity applications:

1. **Top Accent Banner**: A beautiful purple-to-rose header displaying **"GitHub Daily Digest"** and a custom **"Your 24-Hour Code Summary"** badge.
2. **User Profile Section**: A neat sidebar holding the user's current live avatar image, an inline link pointing to their public profile, and the active date in bold.
3. **Stat Dashboard Cards**: Four stylized cards highlighted with distinct colors representing:
   - 🔵 **Commits**: Total count of commit items pushed.
   - 🟣 **Pull Requests**: Total count of PR actions (opened, closed, merged).
   - 💗 **Issues**: Total count of issues opened.
   - 🟡 **Stars**: Total count of repositories starred.
4. **Detailed Feed Sections**:
   - Commits grouped under **"📝 Recent Commits"** showcasing the repository name, commit messages, and high-contrast links containing short SHAs.
   - PR items displaying title, issue number, and status tags (`opened`, `merged`, `closed`) with tailored background highlights.
   - Stars displaying high-visibility links pointing directly to the starred repositories.
5. **No Activity State**: If all counts are zero, the feed neatly transitions into an all-quiet empty view: **"🛌 All quiet on the repository front! No public activity recorded in the last 24 hours."**
6. **Footer Notes**: Transparent code tags showing the database reference log information and build signatures.
