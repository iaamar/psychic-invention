"""Concentrate AI API client."""

from typing import Dict, Any, List, Union, Generator, Optional
from .core import AuthManager, HTTPClient, StreamParser, ResponseParser, UsageTracker


class ConcentrateClient:
    """Concentrate AI API client with modular core components."""
    
    BASE_URL = "https://api.concentrate.ai"
    ENDPOINT = "/v1/responses"
    
    def __init__(self, api_key: Optional[str] = None):
        self.auth = AuthManager(api_key)
        self.http = HTTPClient(self.BASE_URL)
        self.usage = UsageTracker()
        self.response_parser = ResponseParser()
        self.stream_parser = StreamParser()
    
    def create_response(
        self,
        model: str,
        input_text: Union[str, List[Dict[str, str]]],
        stream: bool = False,
        temperature: Optional[float] = None,
        max_output_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        tools: Optional[List[Dict]] = None
    ) -> Union[Dict[str, Any], Generator[Dict[str, Any], None, None]]:
        """Create a response from the Concentrate AI API."""
        payload = {"model": model, "input": input_text}
        
        if stream:
            payload["stream"] = True
        if temperature is not None:
            payload["temperature"] = temperature
        if max_output_tokens is not None:
            payload["max_output_tokens"] = max_output_tokens
        if top_p is not None:
            payload["top_p"] = top_p
        if tools:
            payload["tools"] = tools
        
        headers = self.auth.get_headers()
        return self._stream_response(headers, payload) if stream else self._sync_response(headers, payload)
    
    def _sync_response(self, headers: Dict[str, str], payload: Dict[str, Any]) -> Dict[str, Any]:
        """Make synchronous API request."""
        response = self.http.post(self.ENDPOINT, headers, payload)
        data = response.json()
        self.usage.update(self.response_parser.extract_usage(data))
        return data
    
    def _stream_response(self, headers: Dict[str, str], payload: Dict[str, Any]) -> Generator[Dict[str, Any], None, None]:
        """Make streaming API request."""
        for response in self.http.post_stream(self.ENDPOINT, headers, payload):
            for chunk in self.stream_parser.parse_sse_stream(response):
                if "usage" in chunk:
                    self.usage.update(chunk["usage"])
                yield chunk
    
    def get_usage_stats(self) -> Dict[str, int]:
        """Get usage statistics."""
        return self.usage.get_stats()
    
    def extract_text(self, response: Dict[str, Any]) -> str:
        """Extract text from response."""
        return self.response_parser.extract_text(response)
    
    def create_messages(self, *messages: tuple[str, str]) -> List[Dict[str, str]]:
        """Create message list for multi-turn conversations."""
        return self.response_parser.create_messages(*messages)
