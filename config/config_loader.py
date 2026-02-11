"""
Configuration Loader Module
Loads and manages configuration from YAML file.
"""

import yaml
import os
from typing import Dict, Any, List, Optional
from pathlib import Path


class Config:
    """Configuration manager for the application."""
    
    _instance = None
    _config = None
    
    def __new__(cls):
        """Singleton pattern to ensure only one config instance."""
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize configuration."""
        if self._config is None:
            self.load_config()
    
    def load_config(self, config_path: Optional[str] = None):
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to config file. If None, uses default location.
        """
        if config_path is None:
            # Default to config.yaml in the config directory
            config_path = Path(__file__).parent / "config.yaml"
        
        try:
            with open(config_path, 'r') as f:
                self._config = yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}\n"
                "Please ensure config.yaml exists in the config/ directory."
            )
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML configuration: {e}")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation path.
        
        Args:
            key_path: Dot-separated path (e.g., "models.gpt.name")
            default: Default value if key not found
            
        Returns:
            Configuration value or default
            
        Example:
            config.get("models.gpt.name")  # Returns "gpt-5.2"
        """
        keys = key_path.split('.')
        value = self._config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def get_model_config(self, model_key: str) -> Dict[str, Any]:
        """
        Get full configuration for a model.
        
        Args:
            model_key: Model key (e.g., "gpt", "claude", "gemini")
            
        Returns:
            Dictionary with model configuration
        """
        return self.get(f"models.{model_key}", {})
    
    def get_model_name(self, model_key: str) -> str:
        """Get model name (e.g., "gpt-5.2")."""
        return self.get(f"models.{model_key}.name", model_key)
    
    def get_temperature(self, context: str, model_key: Optional[str] = None) -> float:
        """
        Get temperature for a specific context.
        
        Args:
            context: Context like "debate", "consensus", etc.
            model_key: Optional model key to get model-specific temperature
            
        Returns:
            Temperature value
        """
        if model_key:
            temp = self.get(f"models.{model_key}.{context}.temperature")
            if temp is not None:
                return temp
        
        return self.get(f"{context}.default_temperature", 0.7)
    
    def get_max_tokens(self, context: str, model_key: Optional[str] = None) -> int:
        """
        Get max tokens for a specific context.
        
        Args:
            context: Context like "debate", "consensus", etc.
            model_key: Optional model key to get model-specific tokens
            
        Returns:
            Max tokens value
        """
        if model_key:
            tokens = self.get(f"models.{model_key}.{context}.max_tokens")
            if tokens is not None:
                return tokens
        
        return self.get(f"{context}.default_max_tokens", 500)
    
    def get_system_prompt(self, context: str, model_key: Optional[str] = None) -> Optional[str]:
        """
        Get system prompt for a specific context.
        
        Args:
            context: Context like "debate", "consensus", etc.
            model_key: Optional model key to get model-specific prompt
            
        Returns:
            System prompt or None
        """
        if model_key:
            prompt = self.get(f"models.{model_key}.{context}.system_prompt")
            if prompt is not None:
                return prompt
        
        return self.get(f"{context}.system_prompt")
    
    def get_prompt_template(self, template_name: str) -> str:
        """
        Get a prompt template.
        
        Args:
            template_name: Name of the template
            
        Returns:
            Template string
        """
        return self.get(f"prompts.{template_name}", "")
    
    def format_prompt(self, template_name: str, **kwargs) -> str:
        """
        Get and format a prompt template with variables.
        
        Args:
            template_name: Name of the template
            **kwargs: Variables to format the template with
            
        Returns:
            Formatted prompt string
        """
        template = self.get_prompt_template(template_name)
        return template.format(**kwargs)
    
    def get_debate_topics(self) -> List[Dict[str, str]]:
        """Get list of debate topics."""
        return self.get("debate_topics", [])
    
    def get_test_prompt(self, prompt_type: str) -> str:
        """Get a test prompt by type."""
        return self.get(f"test_prompts.{prompt_type}", "")
    
    def get_app_setting(self, setting: str) -> Any:
        """Get an application setting."""
        return self.get(f"app.{setting}")
    
    def reload(self):
        """Reload configuration from file."""
        self._config = None
        self.load_config()


# Create global config instance
config = Config()


# Convenience functions for common operations
def get_model_name(model_key: str) -> str:
    """Get model name from key."""
    return config.get_model_name(model_key)


def get_debate_config(model_key: str) -> Dict[str, Any]:
    """Get debate configuration for a model."""
    return {
        'temperature': config.get_temperature('debate', model_key),
        'max_tokens': config.get_max_tokens('debate', model_key),
        'system_prompt': config.get_system_prompt('debate', model_key)
    }


def get_consensus_config() -> Dict[str, Any]:
    """Get consensus configuration."""
    return {
        'temperature': config.get_temperature('consensus'),
        'max_tokens': config.get_max_tokens('consensus'),
        'system_prompt': config.get_system_prompt('consensus')
    }
