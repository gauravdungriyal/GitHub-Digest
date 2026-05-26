# ☁️ AWS Lambda + EventBridge Deployment Guide

This guide provides step-by-step instructions to deploy your **GitHub Activity Digest Bot** as a serverless AWS Lambda function triggered automatically every day at 8:00 AM using Amazon EventBridge. 

Hosting this in Lambda is **100% serverless**, requires **0% local CPU**, and falls completely within the **AWS Free Tier ($0.00/month)**.

---

## 🛠️ Deployment Steps Overview

1. [Package the Code & Dependencies](#1-package-the-code--dependencies)
2. [Create the AWS Lambda Function](#2-create-the-aws-lambda-function)
3. [Upload Code & Configure Handler](#3-upload-code--configure-handler)
4. [Set Up Environment Variables](#4-set-up-environment-variables)
5. [Configure IAM Permissions](#5-configure-iam-permissions)
6. [Configure EventBridge Daily Schedule (Cron)](#6-configure-eventbridge-daily-schedule-cron)
7. [Test the Deployment](#7-test-the-deployment)

---

## 1. Package the Code & Dependencies

AWS Lambda requires your Python source files and external dependencies (like `requests` and `python-dotenv`) to be uploaded in a single `.zip` file. Since `boto3` is already built into the AWS Lambda environment, we do not need to pack it!

Open **Powershell** in your workspace (`d:\Git-Hub-Daily-Digest`) and run this script to create a clean, fully-packaged deployment archive:

```powershell
# Create a temporary packaging directory
New-Item -ItemType Directory -Path .\package

# Copy external dependencies from the virtual environment
Copy-Item -Path .\venv\Lib\site-packages\requests -Destination .\package\requests -Recurse
Copy-Item -Path .\venv\Lib\site-packages\urllib3 -Destination .\package\urllib3 -Recurse
Copy-Item -Path .\venv\Lib\site-packages\certifi -Destination .\package\certifi -Recurse
Copy-Item -Path .\venv\Lib\site-packages\charset_normalizer -Destination .\package\charset_normalizer -Recurse
Copy-Item -Path .\venv\Lib\site-packages\idna -Destination .\package\idna -Recurse
Copy-Item -Path .\venv\Lib\site-packages\dotenv -Destination .\package\dotenv -Recurse

# Copy our application source code and template folders
Copy-Item -Path .\src -Destination .\package\src -Recurse
Copy-Item -Path .\templates -Destination .\package\templates -Recurse
Copy-Item -Path .\main.py -Destination .\package\main.py
Copy-Item -Path .\lambda_function.py -Destination .\package\lambda_function.py

# Zip the contents of the package folder into a deployment package
Compress-Archive -Path .\package\* -DestinationPath .\deployment_package.zip -Force

# Clean up the temporary packaging folder
Remove-Item -Path .\package -Recurse -Force
```

This will generate a clean **`deployment_package.zip`** in the root of your workspace directory.

---

## 2. Create the AWS Lambda Function

1. Log in to the [AWS Management Console](https://console.aws.amazon.com/).
2. Navigate to the **AWS Lambda** service.
3. Click the **Create function** button in the top right.
4. Select **Author from scratch** and configure:
   - **Function name:** `github-daily-digest-bot`
   - **Runtime:** Select **Python 3.11** or **Python 3.12**.
   - **Architecture:** Keep `x86_64`.
5. Under *Permissions*, expand *Change default execution role* and select **Create a new role with basic Lambda permissions** (this creates a log group in CloudWatch automatically).
6. Click **Create function**.

---

## 3. Upload Code & Configure Handler

1. In the Lambda Console, select the **Code** tab.
2. In the *Code source* pane, click the **Upload from** dropdown on the right and select **.zip file**.
3. Click **Upload**, select the **`deployment_package.zip`** file generated in Step 1, and click **Save**.
4. Scroll down to the **Runtime settings** section and click **Edit**.
5. Change the **Handler** setting from `lambda_function.py`'s default to:
   ```text
   lambda_function.lambda_handler
   ```
6. Click **Save**.

---

## 4. Set Up Environment Variables

Since we do not upload our local `.env` file to AWS Lambda, we configure environment variables directly in the AWS console:

1. Select the **Configuration** tab for your function.
2. In the left-hand menu, select **Environment variables**.
3. Click **Edit**, then click **Add environment variable** to insert your values:

| Key | Value |
|---|---|
| `GITHUB_USERNAME` | `your_github_username` |
| `GITHUB_TOKEN` | `your_github_personal_access_token` |
| `AWS_REGION` | `your_aws_region` |
| `AWS_ACCESS_KEY_ID` | `your_aws_access_key_id` |
| `AWS_SECRET_ACCESS_KEY` | `your_aws_secret_access_key` |
| `EMAIL_FROM` | `your_sender_email@example.com` |
| `EMAIL_TO` | `your_recipient_email@example.com` |

4. Click **Save**.

---

## 5. Configure IAM Permissions

Your Lambda function uses an IAM execution role to run. By default, it can only write logs. We must grant it permission to send emails via AWS SES:

1. Under the **Configuration** tab, select **Permissions** from the left-hand menu.
2. Under *Role name*, click the active hyperlink (e.g., `github-daily-digest-bot-role-...`) to open the IAM role console.
3. In the IAM console, click **Add permissions** ➔ **Attach policies**.
4. Search for the **`AmazonSESFullAccess`** policy (or attach a policy with `ses:SendRawEmail` permissions).
5. Check the box next to it and click **Add permissions**.
6. Close the IAM tab and return to the Lambda console.

---

## 6. Configure EventBridge Daily Schedule (Cron)

To trigger the function automatically every morning at 8:00 AM:

1. In the Lambda Console *Function overview* pane, click **+ Add trigger**.
2. Select **EventBridge (CloudWatch Events)** from the dropdown.
3. Configuration settings:
   - **Rule:** Select **Create a new rule**.
   - **Rule name:** `github-digest-daily-trigger`
   - **Rule type:** Select **Schedule expression**.
   - **Schedule expression:** Paste the cron syntax below to run daily at 8:00 AM UTC (adjust time zone difference if needed):
     ```text
     cron(0 8 * * ? *)
     ```
4. Click **Add**.

---

## 7. Test the Deployment

To verify that everything is working perfectly in the cloud:

1. Select the **Test** tab at the top.
2. Configure a new test event:
   - **Event name:** `TestRun`
   - **Event JSON:** Leave it as default `{}` (the JSON content doesn't matter).
3. Click **Save**, then click the **Test** button in the top right.
4. The execution will begin. Once complete, you will see a green **Execution result: succeeded** banner.
5. Check your inbox—you will find your daily activity digest delivered directly from your serverless AWS Lambda function!
