from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any

class DigestBuilder:
    """Aggregates and formats GitHub API events into a structured activity digest."""
    
    @staticmethod
    def parse_github_datetime(dt_str: str) -> datetime:
        """Parses ISO-8601 datetime strings from GitHub API (handling 'Z' or offset formats)."""
        # Replace Z with UTC offset
        if dt_str.endswith("Z"):
            dt_str = dt_str[:-1] + "+00:00"
        return datetime.fromisoformat(dt_str)

    def build_digest(self, username: str, events: List[Dict[str, Any]], hours: int = 24) -> Dict[str, Any]:
        """
        Processes a list of raw GitHub events from the last N hours and aggregates them by type.
        
        Args:
            username: The GitHub user being tracked.
            events: Raw events array from GitHub API.
            hours: Time frame in hours to filter activity (default 24).
            
        Returns:
            A structured dictionary containing aggregated activity.
        """
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        # Structure for aggregated results
        digest = {
            "username": username,
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "period_hours": hours,
            "summary": {
                "commits_count": 0,
                "prs_count": 0,
                "issues_count": 0,
                "stars_count": 0
            },
            "activity": {
                "commits": [],     # List of {repo, message, sha, url}
                "prs": [],         # List of {repo, title, number, url, action}
                "issues": [],      # List of {repo, title, number, url, action}
                "stars": []        # List of {repo, url}
            }
        }
        
        # Track unique commits/PRs/Issues to prevent duplicate counts from API pagination/overlapping events
        seen_commits = set()
        seen_prs = set()
        seen_issues = set()
        seen_stars = set()

        for event in events:
            # Check event creation time
            created_at_str = event.get("created_at")
            if not created_at_str:
                continue
                
            event_time = self.parse_github_datetime(created_at_str)
            if event_time < cutoff_time:
                # Events are sorted chronologically descending; once we go past cutoff, we can stop
                # Note: GitHub API sometimes has slightly out-of-order items, so we'll continue rather than break, just to be safe.
                continue
                
            event_type = event.get("type")
            repo = event.get("repo", {})
            repo_name = repo.get("name", "Unknown/Repo")
            repo_url = f"https://github.com/{repo_name}"
            payload = event.get("payload", {})

            # 1. Handle Commits (PushEvent)
            if event_type == "PushEvent":
                commits = payload.get("commits", [])
                for commit in commits:
                    sha = commit.get("sha")
                    if sha and sha not in seen_commits:
                        seen_commits.add(sha)
                        commit_url = f"https://github.com/{repo_name}/commit/{sha}"
                        digest["activity"]["commits"].append({
                            "repo": repo_name,
                            "message": commit.get("message", "No commit message").split("\n")[0],
                            "sha": sha[:7],
                            "url": commit_url
                        })
                        digest["summary"]["commits_count"] += 1

            # 2. Handle Pull Requests (PullRequestEvent)
            elif event_type == "PullRequestEvent":
                action = payload.get("action")
                pr = payload.get("pull_request", {})
                pr_id = pr.get("id")
                
                # We specifically focus on PR actions (opened, closed, merged, etc.)
                # PR opened is the main requirement, but we can capture merged/closed as well.
                if pr_id and pr_id not in seen_prs:
                    seen_prs.add(pr_id)
                    title = pr.get("title", "Untitled PR")
                    number = pr.get("number")
                    pr_url = pr.get("html_url", repo_url)
                    
                    # Determine exact PR status
                    if action == "closed" and pr.get("merged") is True:
                        display_action = "merged"
                    else:
                        display_action = action or "updated"
                        
                    digest["activity"]["prs"].append({
                        "repo": repo_name,
                        "title": title,
                        "number": number,
                        "url": pr_url,
                        "action": display_action
                    })
                    digest["summary"]["prs_count"] += 1

            # 3. Handle Issues Opened (IssuesEvent)
            elif event_type == "IssuesEvent":
                action = payload.get("action")
                # We specifically capture issues "opened" as requested
                if action == "opened":
                    issue = payload.get("issue", {})
                    issue_id = issue.get("id")
                    if issue_id and issue_id not in seen_issues:
                        seen_issues.add(issue_id)
                        title = issue.get("title", "Untitled Issue")
                        number = issue.get("number")
                        issue_url = issue.get("html_url", repo_url)
                        
                        digest["activity"]["issues"].append({
                            "repo": repo_name,
                            "title": title,
                            "number": number,
                            "url": issue_url,
                            "action": "opened"
                        })
                        digest["summary"]["issues_count"] += 1

            # 4. Handle Repo Stars Given (WatchEvent)
            elif event_type == "WatchEvent":
                action = payload.get("action")
                if action == "started": # started = starred
                    if repo_name not in seen_stars:
                        seen_stars.add(repo_name)
                        digest["activity"]["stars"].append({
                            "repo": repo_name,
                            "url": repo_url
                        })
                        digest["summary"]["stars_count"] += 1

        return digest
