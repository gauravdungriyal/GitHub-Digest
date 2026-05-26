# 🚀 GitHub Activity Digest Bot - Step-by-Step Setup Guide

This guide will walk you through setting up and running your **GitHub Activity Digest Bot** from scratch. 

---

## 📋 Steps Overview

1. [Install Python 3.11+](#1-install-python-311)
2. [Verify the Project Workspace](#2-verify-the-project-workspace)
3. [Set Up a Virtual Environment & Install Dependencies](#3-set-up-a-virtual-environment--install-dependencies)
4. [Configure the Environment (`.env`)](#4-configure-the-environment-env)
5. [AWS SES Setup Instructions](#5-aws-ses-setup-instructions)
6. [Run the Bot (CLI Run vs. Scheduler Run)](#6-run-the-bot)
7. [Verify Database Logs](#7-verify-database-logs)

---

## 1. Install Python 3.11+
Ensure Python is installed on your Windows machine:
- Open Powershell or CMD.
- Run:
  ```powershell
  python --version
  ```
- If not installed, download the installer from [python.org](https://www.python.org/downloads/) (make sure to tick the checkbox **"Add Python to PATH"** during installation).

---

## 2. Verify the Project Workspace
Ensure all project files are located in your workspace directory: `d:\Git-Hub-Daily-Digest`. The workspace contains:
- `src/` (holds the database, API client, builder, email sender, and scheduler modules)
- `templates/email_template.html` (the HTML email template)
- `main.py` (CLI entryway)
- `requirements.txt` (dependencies)

---

## 3. Set Up a Virtual Environment & Install Dependencies

Setting up a virtual environment isolates your dependencies. In Powershell:

```powershell
# Navigate to the workspace
cd d:\Git-Hub-Daily-Digest

# Create a virtual environment named "venv"
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

---

## 4. Configure the Environment (`.env`)

Generate your local `.env` configuration file:
```powershell
copy .env.example .env
```

Open `.env` in a text editor and update the following settings:

```ini
# GitHub Settings
GITHUB_USERNAME=your-target-username
GITHUB_TOKEN=your-github-personal-access-token   # Optional but highly recommended

# AWS SES Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-aws-access-key-id
AWS_SECRET_ACCESS_KEY=your-aws-secret-access-key

# Email Dispatch Settings
EMAIL_FROM=verified-sender-email@domain.com
EMAIL_TO=verified-recipient-email@domain.com
```
### 🗝️ How to get a GitHub Personal Access Token (PAT)
If you track active repositories, GitHub's unauthenticated API is capped at **60 requests per hour**. Authenticating with a token raises this limit to **5,000 requests per hour**:
1. Log in to [GitHub](https://github.com).
2. Go to **Settings** ➔ **Developer Settings** ➔ **Personal access tokens** ➔ **Fine-grained tokens** (or Tokens classic).
3. Click **Generate new token**.
4. Grant read access to public repositories (or standard metadata permissions for classic).
5. Copy the generated token string into `GITHUB_TOKEN` in your `.env`.

---

## 5. AWS SES Setup Instructions

To send emails using AWS SES (Simple Email Service), you must configure AWS IAM credentials and verify your email addresses.

### 🔑 Step 1: Set Up AWS IAM Credentials
1. Log in to your [AWS Management Console](https://console.aws.amazon.com/).
2. Navigate to the **IAM (Identity and Access Management)** service.
3. Create a new IAM user (e.g., `github-digest-bot`).
4. Under permissions, attach the following policy directly to grant email-sending capability:
   - Search for and select the **`AmazonSESFullAccess`** policy, OR create a custom inline policy with the following permissions:
     ```json
     {
         "Version": "2012-10-17",
         "Statement": [
             {
                 "Effect": "Allow",
                 "Action": "ses:SendRawEmail",
                 "Resource": "*"
             }
         ]
     }
     ```
5. Complete user creation and navigate to the **Security credentials** tab for this user.
6. Scroll down to **Access keys** and click **Create access key**.
7. Choose **Command Line Interface (CLI)** or **Application integration** as the use case, click Next, and click Create.
8. Copy your **`AWS_ACCESS_KEY_ID`** and **`AWS_SECRET_ACCESS_KEY`** and paste them into your `.env` file.

### 📧 Step 2: Verify Email Identities in SES
By default, new AWS accounts are placed in the **SES Sandbox environment**, which restricts sending to verified emails only:
1. Navigate to the **Amazon SES (Simple Email Service)** service console.
2. In the left-hand navigation bar, click on **Verified identities**.
3. Click the **Create identity** button.
4. Select **Email address**, enter your sender email (e.g., `verified-sender-email@domain.com`), and click **Create identity**.
5. Check your inbox for a verification email from AWS and click the confirmation link.
6. If your SES account is still in sandbox mode, **repeat the steps above** to verify your recipient email address (`EMAIL_TO`) as well. Both emails must be verified.

---

## 6. Run the Bot

With your `.env` configured, you can launch the application in two ways:

### ⚡ Run Immediately
Trigger an immediate fetch, compile, and send operation:
```powershell
python main.py run
```
**Example console output:**
```text
2026-05-26 16:55:00,012 [INFO] --- Starting Digest Run for user 'octocat' on 2026-05-26 ---
2026-05-26 16:55:00,015 [INFO] Fetching public events for 'octocat'...
2026-05-26 16:55:00,750 [INFO] Processing activities into an aggregated daily digest...
2026-05-26 16:55:00,755 [INFO] Compiling HTML and dispatching email summary to 'recipient@domain.com'...
2026-05-26 16:55:01,840 [INFO] Email summary dispatched successfully!
2026-05-26 16:55:01,845 [INFO] Recording execution payload and completion time to database...
2026-05-26 16:55:01,860 [INFO] Database record stored successfully. Run complete!
```

*Note: If you run this a second time on the same day, the bot will notice the database entry and output:*
```text
2026-05-26 16:56:10,120 [INFO] Duplicate Send Prevention: A digest has already been sent to 'octocat' for date 2026-05-26. Skipping.
```

### 🕒 Run the Daily Scheduler
Launch the background scheduler, which remains active and executes the digest workflow daily at **8:00 AM** local time:
```powershell
python main.py schedule
```
**Example console output:**
```text
2026-05-26 16:57:00,200 [INFO] Initializing schedule... Job registered to run daily at 08:00.
2026-05-26 16:57:00,201 [INFO] Scheduler started successfully. Press Ctrl+C to terminate.
```

---

## 7. Verify Database Logs

The bot saves all records in a local SQLite file named `digest.db`. You can verify this database using any SQLite client (e.g. [DB Browser for SQLite](https://sqlitebrowser.org/)) or command line tool:

```powershell
# Open SQLite console
sqlite3 digest.db

# Query execution logs
SELECT id, username, date, email_sent_at FROM digests;
```
