import os
import boto3
from botocore.exceptions import ClientError
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, Any, Optional

class EmailSender:
    """Formats digest payloads into rich HTML layouts and dispatches them via AWS SES."""
    
    def __init__(self, email_from: str, aws_region: str = "us-east-1"):
        """
        Initializes the email dispatcher with AWS SES credentials.
        """
        self.email_from = email_from
        self.aws_region = aws_region
        self.client = boto3.client('ses', region_name=self.aws_region)
        
        # Load the HTML template
        template_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
        self.template_path = os.path.join(template_dir, "email_template.html")

    def _render_commits(self, commits: list) -> str:
        if not commits:
            return ""
        
        items_html = ""
        for commit in commits:
            items_html += f"""
            <li class="activity-item">
                <div class="activity-repo">{commit['repo']}</div>
                <div class="activity-desc">{commit['message']}</div>
                <div class="activity-meta">
                    <span class="badge badge-commit">commit</span>
                    <a href="{commit['url']}" target="_blank" class="activity-link"><code>{commit['sha']}</code></a>
                </div>
            </li>
            """
            
        return f"""
        <div class="section-title">📝 Recent Commits ({len(commits)})</div>
        <ul class="activity-list">
            {items_html}
        </ul>
        """

    def _render_prs(self, prs: list) -> str:
        if not prs:
            return ""
        
        items_html = ""
        for pr in prs:
            action_badge_class = f"badge-{pr['action']}" if pr['action'] in ['opened', 'merged', 'closed'] else "badge-commit"
            items_html += f"""
            <li class="activity-item">
                <div class="activity-repo">{pr['repo']}</div>
                <div class="activity-desc">{pr['title']}</div>
                <div class="activity-meta">
                    <span class="badge {action_badge_class}">{pr['action']}</span>
                    <a href="{pr['url']}" target="_blank" class="activity-link">#{pr['number']}</a>
                </div>
            </li>
            """
            
        return f"""
        <div class="section-title">🔀 Pull Requests ({len(prs)})</div>
        <ul class="activity-list">
            {items_html}
        </ul>
        """

    def _render_issues(self, issues: list) -> str:
        if not issues:
            return ""
        
        items_html = ""
        for issue in issues:
            items_html += f"""
            <li class="activity-item">
                <div class="activity-repo">{issue['repo']}</div>
                <div class="activity-desc">{issue['title']}</div>
                <div class="activity-meta">
                    <span class="badge badge-opened">opened</span>
                    <a href="{issue['url']}" target="_blank" class="activity-link">#{issue['number']}</a>
                </div>
            </li>
            """
            
        return f"""
        <div class="section-title">⚠️ Issues Opened ({len(issues)})</div>
        <ul class="activity-list">
            {items_html}
        </ul>
        """

    def _render_stars(self, stars: list) -> str:
        if not stars:
            return ""
        
        items_html = ""
        for star in stars:
            items_html += f"""
            <li class="activity-item">
                <div class="activity-desc">
                    ⭐ Starred repo <a href="{star['url']}" target="_blank" class="activity-link" style="font-size: 14px; font-weight: 700;">{star['repo']}</a>
                </div>
            </li>
            """
            
        return f"""
        <div class="section-title">⭐ Repositories Starred ({len(stars)})</div>
        <ul class="activity-list">
            {items_html}
        </ul>
        """

    def _render_no_activity(self, is_empty: bool) -> str:
        if not is_empty:
            return ""
        return """
        <div class="empty-state">
            <div class="empty-icon">🛌</div>
            <div class="empty-text">All quiet on the repository front! No public activity recorded in the last 24 hours.</div>
        </div>
        """

    def generate_html(self, digest: Dict[str, Any]) -> str:
        """
        Populates the email template with the aggregated activity digest data.
        """
        with open(self.template_path, "r", encoding="utf-8") as f:
            template_content = f.read()

        username = digest["username"]
        # Use direct github URL for user avatar. Works flawlessly.
        avatar_url = f"https://github.com/{username}.png"
        date_str = digest["date"]
        
        summary = digest["summary"]
        activity = digest["activity"]
        
        # Determine if there is any activity
        total_actions = sum(summary.values())
        is_empty = total_actions == 0

        # Render sections
        commits_section = self._render_commits(activity.get("commits", []))
        prs_section = self._render_prs(activity.get("prs", []))
        issues_section = self._render_issues(activity.get("issues", []))
        stars_section = self._render_stars(activity.get("stars", []))
        no_activity_section = self._render_no_activity(is_empty)

        # Build replacements mapping
        replacements = {
            "{{username}}": username,
            "{{avatar_url}}": avatar_url,
            "{{date}}": date_str,
            "{{commits_count}}": str(summary["commits_count"]),
            "{{prs_count}}": str(summary["prs_count"]),
            "{{issues_count}}": str(summary["issues_count"]),
            "{{stars_count}}": str(summary["stars_count"]),
            "{{commits_section}}": commits_section,
            "{{prs_section}}": prs_section,
            "{{issues_section}}": issues_section,
            "{{stars_section}}": stars_section,
            "{{no_activity_section}}": no_activity_section
        }

        # Substitute fields
        rendered_html = template_content
        for placeholder, value in replacements.items():
            rendered_html = rendered_html.replace(placeholder, value)

        return rendered_html

    def send_email(self, recipient: str, digest: Dict[str, Any]) -> None:
        """
        Compiles the HTML digest and dispatches it over AWS SES.
        """
        html_content = self.generate_html(digest)
        
        # Create Message Container
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"GitHub Activity Digest: {digest['username']} ({digest['date']})"
        msg["From"] = self.email_from
        msg["To"] = recipient
        
        # Set message body
        msg.attach(MIMEText(html_content, "html"))
        
        try:
            # Send raw email via AWS SES
            response = self.client.send_raw_email(
                Source=self.email_from,
                Destinations=[recipient],
                RawMessage={
                    'Data': msg.as_string(),
                }
            )
        except ClientError as e:
            raise RuntimeError(f"AWS SES client error sending email: {e.response['Error']['Message']}")
