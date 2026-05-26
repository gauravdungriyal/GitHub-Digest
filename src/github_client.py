import requests
from typing import List, Dict, Any, Optional

class GitHubClient:
    """Client to interact with the GitHub REST API and fetch user activity."""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, token: Optional[str] = None):
        """
        Initializes the GitHub API client.
        
        Args:
            token: Optional GitHub Personal Access Token (PAT) for authenticated requests.
        """
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "GitHub-Activity-Digest-Bot"
        })
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})

    def fetch_user_events(self, username: str, per_page: int = 100) -> List[Dict[str, Any]]:
        """
        Fetches the public events list for a given GitHub username.
        
        Args:
            username: The target GitHub username.
            per_page: Number of events to fetch per page (up to 100).
            
        Returns:
            A list of dictionary objects representing public events.
            
        Raises:
            ValueError: If the user is not found or the API request is unauthorized.
            Exception: For generic HTTP errors or network connection issues.
        """
        url = f"{self.BASE_URL}/users/{username}/events/public"
        params = {"per_page": per_page}
        
        try:
            response = self.session.get(url, params=params, timeout=15)
            
            # Handle rate limit and other specific errors
            if response.status_code == 404:
                raise ValueError(f"GitHub user '{username}' was not found.")
            elif response.status_code == 401:
                raise ValueError("Unauthorized. Please check your GITHUB_TOKEN.")
            elif response.status_code == 403:
                # Check for rate limit exhaustion
                rate_limit_remaining = response.headers.get("X-RateLimit-Remaining")
                if rate_limit_remaining == "0":
                    raise Exception("GitHub API rate limit exceeded. Please configure a GITHUB_TOKEN.")
                raise ValueError("Access Forbidden. Please check your credentials or permissions.")
            
            response.raise_for_status()
            events = response.json()
            
            if not isinstance(events, list):
                return []
                
            return events
            
        except requests.exceptions.Timeout:
            raise Exception("Request to GitHub API timed out. Please check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to communicate with GitHub API: {str(e)}")
