"""Core utilities for Concentrate AI API client."""

import os
import json
import requests
from typing import Dict, Any, List, Optional, Generator
from dotenv import load_dotenv
from requests.exceptions import Timeout, RequestException

load_dotenv()


class AuthManager:
    """Manages API key authentication."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("CONCENTRATE_API_KEY")
        if not self.api_key:
            raise ValueError("API key required. Set CONCENTRATE_API_KEY environment variable.")
    
    def get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "accept": "application/json"
        }
    
    def get_api_key(self) -> str:
        return self.api_key


class HTTPClient:
    """HTTP client for Concentrate AI API requests."""
    
    def __init__(self, base_url: str, timeout: int = 60):
        self.base_url = base_url
        self.timeout = timeout
    
    def post(self, endpoint: str, headers: Dict[str, str], payload: Dict[str, Any]) -> requests.Response:
        """Make synchronous POST request."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            
            if response.status_code == 200:
                return response
            elif response.status_code == 402:
                raise Exception("Insufficient credits - please add funds")
            elif response.status_code == 424:
                raise Exception("Provider error - the upstream provider failed")
            else:
                raise Exception(f"Error {response.status_code}: {response.text}")
                
        except Timeout:
            raise Exception("Request timed out")
        except RequestException as e:
            raise Exception(f"Request failed: {e}")
    
    def post_stream(self, endpoint: str, headers: Dict[str, str], payload: Dict[str, Any]) -> Generator[requests.Response, None, None]:
        """Make streaming POST request."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.post(url, headers=headers, json=payload, stream=True, timeout=self.timeout)
            
            if response.status_code != 200:
                raise Exception(f"Error {response.status_code}: {response.text}")
            
            yield response
                
        except Timeout:
            raise Exception("Request timed out")
        except RequestException as e:
            raise Exception(f"Request failed: {e}")


class StreamParser:
    """Parses SSE streams from the API."""
    
    @staticmethod
    def parse_sse_stream(response: requests.Response) -> Generator[Dict[str, Any], None, None]:
        """Parse Server-Sent Events stream."""
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data_str = line_str[6:]
                    if data_str.strip() == '[DONE]':
                        break
                    try:
                        yield json.loads(data_str)
                    except json.JSONDecodeError:
                        continue


class ResponseParser:
    """Parses and extracts content from API responses."""
    
    @staticmethod
    def extract_text(response: Dict[str, Any]) -> str:
        """Extract text content from response."""
        try:
            output = response.get("output", [])
            if output and len(output) > 0:
                content = output[0].get("content", [])
                if content and len(content) > 0:
                    return content[0].get("text", "")
            return ""
        except (KeyError, IndexError, TypeError):
            return ""
    
    @staticmethod
    def extract_delta(chunk: Dict[str, Any]) -> str:
        """Extract text delta from streaming chunk."""
        try:
            output = chunk.get("output", [])
            if output and len(output) > 0:
                content = output[0].get("content", [])
                if content and len(content) > 0:
                    return content[0].get("text", "")
            return ""
        except (KeyError, IndexError, TypeError):
            return ""
    
    @staticmethod
    def extract_usage(response: Dict[str, Any]) -> Dict[str, int]:
        """Extract usage statistics from response."""
        return response.get("usage", {})
    
    @staticmethod
    def extract_model(response: Dict[str, Any]) -> str:
        """Extract actual model used from response."""
        return response.get("model", "")
    
    @staticmethod
    def create_messages(*messages: tuple[str, str]) -> List[Dict[str, str]]:
        """Helper to create message list for multi-turn conversations."""
        return [{"role": role, "content": content} for role, content in messages]


class UsageTracker:
    """Tracks API usage statistics."""
    
    def __init__(self):
        self.stats = {
            "total_tokens": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "requests": 0
        }
    
    def update(self, usage: Dict[str, Any]) -> None:
        """Update usage statistics from API response."""
        self.stats["requests"] += 1
        self.stats["total_tokens"] += usage.get("total_tokens", 0)
        self.stats["input_tokens"] += usage.get("input_tokens", 0)
        self.stats["output_tokens"] += usage.get("output_tokens", 0)
    
    def get_stats(self) -> Dict[str, int]:
        """Get current usage statistics."""
        return self.stats.copy()
    
    def reset(self) -> None:
        """Reset all statistics to zero."""
        self.stats = {
            "total_tokens": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "requests": 0
        }
    
    def get_total_tokens(self) -> int:
        return self.stats["total_tokens"]
    
    def get_request_count(self) -> int:
        return self.stats["requests"]
