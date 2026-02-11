"""
Demo Script - Run a complete demonstration of all features
This runs through each major feature to showcase the application.
"""

from concentrate_client import ConcentrateClient
from debate import AIDebate
from parameter_explorer import ParameterExplorer
from consensus import ConsensusBuilder
from rich.console import Console
from rich.panel import Panel
import time


console = Console()


def demo_intro():
    """Show introduction."""
    console.print("\n" + "="*70)
    console.print("[bold cyan]Concentrate AI Multi-Model Explorer - Full Demo[/bold cyan]")
    console.print("="*70 + "\n")
    
    console.print("This demo will showcase:")
    console.print("  1. AI Debate (2 models debating)")
    console.print("  2. Parameter Exploration (temperature effects)")
    console.print("  3. Multi-Model Consensus (3 providers)")
    console.print("  4. Streaming Demo")
    console.print("\n")
    
    time.sleep(2)


def demo_debate(client: ConcentrateClient):
    """Demo the AI debate feature."""
    console.print("\n[bold yellow]" + "="*70 + "[/bold yellow]")
    console.print("[bold yellow]DEMO 1: AI DEBATE[/bold yellow]")
    console.print("[bold yellow]" + "="*70 + "[/bold yellow]\n")
    
    debate = AIDebate(client)
    
    topic = "Is artificial intelligence more beneficial or harmful to society?"
    model1 = "gpt-5.2"
    model2 = "claude-opus-4-5"
    
    console.print(f"Topic: {topic}")
    console.print(f"GPT-5.2 argues: Beneficial")
    console.print(f"Claude Opus 4.5 argues: Harmful")
    console.print("\nStarting debate in 3 seconds...\n")
    time.sleep(3)
    
    debate.run_debate(
        topic=topic,
        model1=model1,
        model1_position="beneficial to society",
        model2=model2,
        model2_position="harmful to society",
        rounds=2  # Shorter for demo
    )
    
    time.sleep(2)


def demo_parameters(client: ConcentrateClient):
    """Demo parameter exploration."""
    console.print("\n[bold green]" + "="*70 + "[/bold green]")
    console.print("[bold green]DEMO 2: PARAMETER EXPLORATION[/bold green]")
    console.print("[bold green]" + "="*70 + "[/bold green]\n")
    
    explorer = ParameterExplorer(client)
    
    console.print("Testing how temperature affects creativity...")
    console.print("Prompt: 'Write a creative opening line for a science fiction novel.'")
    console.print("\nStarting in 3 seconds...\n")
    time.sleep(3)
    
    prompt = "Write a creative opening line for a science fiction novel."
    temperatures = [0.0, 1.0, 2.0]  # Shortened for demo
    
    explorer.explore_temperature("gpt-5.2", prompt, temperatures)
    
    time.sleep(2)


def demo_consensus(client: ConcentrateClient):
    """Demo multi-model consensus."""
    console.print("\n[bold blue]" + "="*70 + "[/bold blue]")
    console.print("[bold blue]DEMO 3: MULTI-MODEL CONSENSUS[/bold blue]")
    console.print("[bold blue]" + "="*70 + "[/bold blue]\n")
    
    consensus = ConsensusBuilder(client)
    
    question = "What are the key differences between functional and object-oriented programming?"
    
    console.print(f"Question: {question}")
    console.print("\nQuerying 3 different AI providers...")
    console.print("  • OpenAI GPT-5.2")
    console.print("  • Anthropic Claude Opus 4.5")
    console.print("  • Google Gemini 2.5 Pro")
    console.print("\nStarting in 3 seconds...\n")
    time.sleep(3)
    
    consensus.find_consensus(question)
    
    time.sleep(2)


def demo_streaming(client: ConcentrateClient):
    """Demo streaming responses."""
    console.print("\n[bold magenta]" + "="*70 + "[/bold magenta]")
    console.print("[bold magenta]DEMO 4: STREAMING RESPONSE[/bold magenta]")
    console.print("[bold magenta]" + "="*70 + "[/bold magenta]\n")
    
    explorer = ParameterExplorer(client)
    
    console.print("Demonstrating real-time streaming...")
    console.print("Prompt: 'Write a short poem about artificial intelligence.'")
    console.print("\nStarting in 3 seconds...\n")
    time.sleep(3)
    
    explorer.test_streaming(
        "gpt-5.2",
        "Write a short poem about artificial intelligence and humanity."
    )
    
    time.sleep(2)


def demo_conclusion(client: ConcentrateClient):
    """Show final statistics."""
    console.print("\n[bold cyan]" + "="*70 + "[/bold cyan]")
    console.print("[bold cyan]DEMO COMPLETE[/bold cyan]")
    console.print("[bold cyan]" + "="*70 + "[/bold cyan]\n")
    
    stats = client.get_usage_stats()
    
    console.print(Panel(
        f"[bold]Session Statistics[/bold]\n\n"
        f"Total API Requests: [yellow]{stats['requests']}[/yellow]\n"
        f"Total Tokens Used: [yellow]{stats['total_tokens']:,}[/yellow]\n"
        f"  • Input Tokens: [green]{stats['input_tokens']:,}[/green]\n"
        f"  • Output Tokens: [green]{stats['output_tokens']:,}[/green]\n\n"
        f"[bold]Features Demonstrated:[/bold]\n"
        f"  ✓ Multi-provider support (OpenAI, Anthropic, Google)\n"
        f"  ✓ Multi-turn conversations (AI debate)\n"
        f"  ✓ Parameter exploration (temperature, tokens)\n"
        f"  ✓ Consensus building (multiple models)\n"
        f"  ✓ Streaming responses (real-time output)\n"
        f"  ✓ Usage tracking (token counting)",
        border_style="cyan",
        title="[bold]Demo Summary[/bold]"
    ))
    
    console.print("\n[bold]Project Features:[/bold]")
    console.print("  • Unified API client for multiple LLM providers")
    console.print("  • Beautiful terminal UI with Rich library")
    console.print("  • Comprehensive error handling")
    console.print("  • Streaming and non-streaming support")
    console.print("  • Automatic usage tracking")
    console.print("  • Modular, extensible design")
    
    console.print("\n[bold]Files in this project:[/bold]")
    console.print("  • main.py - Interactive menu application")
    console.print("  • concentrate_client.py - API wrapper")
    console.print("  • debate.py - AI debate module")
    console.print("  • parameter_explorer.py - Parameter testing")
    console.print("  • consensus.py - Multi-model consensus")
    console.print("  • test_suite.py - Automated testing")
    console.print("  • WRITEUP.md - Detailed analysis and findings")
    
    console.print("\n[bold green]Thank you for watching this demo![/bold green]\n")


def main():
    """Run the complete demo."""
    try:
        # Initialize
        client = ConcentrateClient()
        
        # Run demos
        demo_intro()
        demo_debate(client)
        demo_parameters(client)
        demo_consensus(client)
        demo_streaming(client)
        demo_conclusion(client)
        
    except ValueError as e:
        console.print(f"\n[red]Configuration error: {e}[/red]")
        console.print("\n[yellow]Make sure to set CONCENTRATE_API_KEY in your .env file[/yellow]")
        console.print("Get your key from: https://app.concentrate.ai")
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Demo interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
