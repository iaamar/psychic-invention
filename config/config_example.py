"""
Example: Using the Configuration System

This script demonstrates how to use the YAML configuration system.
"""

from config import config
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def show_model_configs():
    """Show all model configurations."""
    console.print("\n[bold cyan]Model Configurations[/bold cyan]\n")
    
    table = Table(title="Model Settings", show_header=True)
    table.add_column("Model", style="cyan")
    table.add_column("Name", style="yellow")
    table.add_column("Default Temp", style="magenta")
    table.add_column("Default Tokens", style="green")
    
    for model_key in ["gpt", "claude", "gemini", "auto"]:
        name = config.get_model_name(model_key)
        temp = config.get(f"models.{model_key}.default_temperature", "N/A")
        tokens = config.get(f"models.{model_key}.default_max_tokens", "N/A")
        table.add_row(model_key, name, str(temp), str(tokens))
    
    console.print(table)


def show_debate_config():
    """Show debate-specific configurations."""
    console.print("\n[bold cyan]Debate Configurations[/bold cyan]\n")
    
    table = Table(title="Debate Settings per Model", show_header=True)
    table.add_column("Model", style="cyan")
    table.add_column("Temperature", style="magenta")
    table.add_column("Max Tokens", style="green")
    table.add_column("Has System Prompt", style="yellow")
    
    for model_key in ["gpt", "claude"]:
        temp = config.get(f"models.{model_key}.debate.temperature", "N/A")
        tokens = config.get(f"models.{model_key}.debate.max_tokens", "N/A")
        has_prompt = "Yes" if config.get(f"models.{model_key}.debate.system_prompt") else "No"
        table.add_row(model_key, str(temp), str(tokens), has_prompt)
    
    console.print(table)
    
    # Show default rounds
    default_rounds = config.get("debate.default_rounds", 3)
    console.print(f"\nDefault rounds: [yellow]{default_rounds}[/yellow]")


def show_debate_topics():
    """Show available debate topics."""
    console.print("\n[bold cyan]Debate Topics (from config)[/bold cyan]\n")
    
    topics = config.get_debate_topics()
    
    for i, topic in enumerate(topics, 1):
        console.print(Panel(
            f"[bold]{topic['topic']}[/bold]\n\n"
            f"Position A: [green]{topic['position_a']}[/green]\n"
            f"Position B: [red]{topic['position_b']}[/red]",
            title=f"Topic {i}",
            border_style="cyan"
        ))


def show_prompt_templates():
    """Show available prompt templates."""
    console.print("\n[bold cyan]Prompt Templates[/bold cyan]\n")
    
    templates = [
        "debate_opening_first",
        "debate_opening_second",
        "debate_rebuttal",
        "consensus_synthesis"
    ]
    
    for template_name in templates:
        template = config.get_prompt_template(template_name)
        preview = template[:150] + "..." if len(template) > 150 else template
        
        console.print(f"[bold yellow]{template_name}:[/bold yellow]")
        console.print(f"[dim]{preview}[/dim]\n")


def demonstrate_prompt_formatting():
    """Demonstrate prompt formatting with variables."""
    console.print("\n[bold cyan]Prompt Formatting Example[/bold cyan]\n")
    
    # Format a debate opening prompt
    formatted = config.format_prompt(
        "debate_opening_first",
        topic="Should AI replace human jobs?",
        position="AI should replace repetitive jobs"
    )
    
    console.print(Panel(
        formatted,
        title="Formatted Prompt",
        border_style="green"
    ))


def show_consensus_config():
    """Show consensus configurations."""
    console.print("\n[bold cyan]Consensus Configurations[/bold cyan]\n")
    
    data = [
        ("Default Temperature", config.get_temperature("consensus")),
        ("Default Max Tokens", config.get_max_tokens("consensus")),
        ("Synthesis Model", config.get("consensus.synthesis.model")),
        ("Synthesis Temperature", config.get("consensus.synthesis.temperature")),
        ("Synthesis Max Tokens", config.get("consensus.synthesis.max_tokens")),
    ]
    
    for label, value in data:
        console.print(f"{label}: [yellow]{value}[/yellow]")


def show_test_prompts():
    """Show test prompts."""
    console.print("\n[bold cyan]Test Prompts[/bold cyan]\n")
    
    prompt_types = ["basic", "creative", "technical", "factual", "opinion"]
    
    for prompt_type in prompt_types:
        prompt = config.get_test_prompt(prompt_type)
        console.print(f"[bold]{prompt_type}:[/bold] {prompt}")


def show_app_settings():
    """Show application settings."""
    console.print("\n[bold cyan]Application Settings[/bold cyan]\n")
    
    settings = [
        "default_model",
        "enable_usage_tracking",
        "enable_streaming",
        "request_timeout",
        "retry_attempts",
        "retry_delay"
    ]
    
    for setting in settings:
        value = config.get_app_setting(setting)
        console.print(f"{setting}: [yellow]{value}[/yellow]")


def demonstrate_config_access():
    """Demonstrate different ways to access config."""
    console.print("\n[bold cyan]Config Access Methods[/bold cyan]\n")
    
    examples = [
        ("Dot notation", 'config.get("models.gpt.name")', config.get("models.gpt.name")),
        ("Helper method", 'config.get_model_name("gpt")', config.get_model_name("gpt")),
        ("With default", 'config.get("nonexistent.key", "default")', config.get("nonexistent.key", "default")),
        ("Temperature", 'config.get_temperature("debate", "gpt")', config.get_temperature("debate", "gpt")),
        ("Max tokens", 'config.get_max_tokens("consensus")', config.get_max_tokens("consensus")),
    ]
    
    for label, code, result in examples:
        console.print(f"[bold]{label}:[/bold]")
        console.print(f"  Code: [dim]{code}[/dim]")
        console.print(f"  Result: [yellow]{result}[/yellow]\n")


def main():
    """Run all examples."""
    console.print("\n" + "="*70)
    console.print("[bold cyan]Configuration System Examples[/bold cyan]")
    console.print("="*70)
    
    show_model_configs()
    show_debate_config()
    show_consensus_config()
    show_app_settings()
    show_debate_topics()
    show_test_prompts()
    show_prompt_templates()
    demonstrate_prompt_formatting()
    demonstrate_config_access()
    
    console.print("\n" + "="*70)
    console.print("[bold green]All configuration loaded successfully![/bold green]")
    console.print("="*70 + "\n")
    
    console.print("[dim]Tip: Edit config.yaml to change any of these settings[/dim]")
    console.print("[dim]Then run this script again to see the changes[/dim]\n")


if __name__ == "__main__":
    main()
