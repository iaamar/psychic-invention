"""
Concentrate AI Multi-Model Explorer
Main application with menu-driven interface.
"""

from concentrate_client import ConcentrateClient
from debate import AIDebate
from parameter_explorer import ParameterExplorer
from consensus import ConsensusBuilder
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box
import sys


console = Console()


def display_banner():
    """Display application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║    Concentrate AI Multi-Model Explorer                   ║
║    Explore the power of multiple LLM providers           ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    console.print(banner, style="bold cyan")


def display_menu():
    """Display main menu options."""
    console.print("\n[bold]Available Experiments:[/bold]\n")
    
    console.print("1. [yellow]AI Debate[/yellow]")
    console.print("   Two different AI models debate a topic\n")
    
    console.print("2. [green]Parameter Explorer[/green]")
    console.print("   Test how different parameters affect outputs\n")
    
    console.print("3. [blue]Multi-Model Consensus[/blue]")
    console.print("   Get consensus answers from multiple providers\n")
    
    console.print("4. [magenta]Quick Test[/magenta]")
    console.print("   Simple single-request test\n")
    
    console.print("5. [cyan]View API Usage Stats[/cyan]\n")
    
    console.print("6. [red]Exit[/red]\n")


def run_quick_test(client: ConcentrateClient):
    """Run a quick API test."""
    console.print("\n[bold cyan]Quick API Test[/bold cyan]\n")
    
    # Let user choose model
    console.print("Available models:")
    models = ["gpt-5.2", "claude-opus-4-5", "gemini-2-5-pro", "auto"]
    for i, model in enumerate(models, 1):
        console.print(f"{i}. {model}")
    
    model_choice = Prompt.ask("\nSelect model", choices=["1", "2", "3", "4"], default="1")
    model = models[int(model_choice) - 1]
    
    # Get prompt from user
    prompt = Prompt.ask("\nEnter your prompt", default="Explain quantum computing in simple terms")
    
    # Ask about streaming
    use_stream = Confirm.ask("Enable streaming?", default=True)
    
    console.print(f"\n[bold]Sending request to {model}...[/bold]\n")
    
    try:
        if use_stream:
            console.print("[yellow]Streaming response:[/yellow]\n", end="")
            
            accumulated = ""
            for chunk in client.create_response(
                model=model,
                input_text=prompt,
                stream=True,
                temperature=0.7,
                max_output_tokens=500
            ):
                if "output" in chunk:
                    output = chunk["output"]
                    if output and len(output) > 0:
                        content = output[0].get("content", [])
                        if content and len(content) > 0:
                            delta = content[0].get("text", "")
                            if delta:
                                console.print(delta, end="", style="cyan")
                                accumulated += delta
            
            console.print("\n")
        else:
            response = client.create_response(
                model=model,
                input_text=prompt,
                temperature=0.7,
                max_output_tokens=500
            )
            text = client.extract_text(response)
            usage = response.get("usage", {})
            actual_model = response.get("model", model)
            
            console.print(Panel(
                text,
                title=f"Response from {actual_model}",
                border_style="cyan"
            ))
            
            console.print(f"\n[dim]Tokens used: {usage.get('total_tokens', 0)} "
                         f"(input: {usage.get('input_tokens', 0)}, "
                         f"output: {usage.get('output_tokens', 0)})[/dim]")
        
        console.print("\n[green]✓ Request successful![/green]")
        
    except Exception as e:
        console.print(f"\n[red]✗ Error: {e}[/red]")


def show_usage_stats(client: ConcentrateClient):
    """Display current usage statistics."""
    stats = client.get_usage_stats()
    
    console.print("\n")
    console.print(Panel(
        f"[bold cyan]API Usage Statistics[/bold cyan]\n\n"
        f"Total Requests: [yellow]{stats['requests']}[/yellow]\n"
        f"Total Tokens: [yellow]{stats['total_tokens']:,}[/yellow]\n"
        f"  • Input Tokens: [green]{stats['input_tokens']:,}[/green]\n"
        f"  • Output Tokens: [green]{stats['output_tokens']:,}[/green]\n\n"
        f"[dim]Note: These are cumulative for this session[/dim]",
        border_style="blue",
        box=box.ROUNDED
    ))


def run_debate_menu(client: ConcentrateClient):
    """Run the AI debate experiment."""
    debate = AIDebate(client)
    
    topics = [
        ("Is artificial intelligence more beneficial or harmful to society?", 
         "Beneficial", "Harmful"),
        ("Should remote work be the default for tech companies?",
         "Yes - remote by default", "No - office-first approach"),
        ("Is Python or JavaScript better for beginners learning to code?",
         "Python", "JavaScript"),
        ("Will quantum computing make current encryption obsolete?",
         "Yes - obsolete", "No - still secure")
    ]
    
    console.print("\n[bold]Available debate topics:[/bold]\n")
    for i, (topic, pos1, pos2) in enumerate(topics, 1):
        console.print(f"{i}. {topic}")
        console.print(f"   [dim]Position A: {pos1} | Position B: {pos2}[/dim]\n")
    
    choice = Prompt.ask("Select a topic", choices=["1", "2", "3", "4"], default="1")
    topic_idx = int(choice) - 1
    topic, pos1, pos2 = topics[topic_idx]
    
    rounds = int(Prompt.ask("Number of rounds", default="3"))
    
    # Fixed models for debate
    model1 = "gpt-5.2"
    model2 = "claude-opus-4-5"
    
    console.print(f"\n[yellow]{model1}[/yellow] will argue: {pos1}")
    console.print(f"[green]{model2}[/green] will argue: {pos2}")
    
    if Confirm.ask("\nStart debate?", default=True):
        debate.run_debate(topic, model1, pos1, model2, pos2, rounds)


def run_parameter_menu(client: ConcentrateClient):
    """Run the parameter explorer experiment."""
    explorer = ParameterExplorer(client)
    
    console.print("\n[bold]Parameter exploration options:[/bold]\n")
    console.print("1. Temperature effects")
    console.print("2. Max tokens effects")
    console.print("3. Model comparison")
    console.print("4. Streaming test")
    
    choice = Prompt.ask("Select option", choices=["1", "2", "3", "4"], default="1")
    
    if choice == "1":
        prompt = Prompt.ask(
            "\nEnter prompt",
            default="Write a creative opening line for a science fiction novel."
        )
        explorer.explore_temperature("gpt-5.2", prompt)
    
    elif choice == "2":
        prompt = Prompt.ask(
            "\nEnter prompt",
            default="Explain the concept of recursion in programming with examples."
        )
        explorer.explore_max_tokens("gpt-5.2", prompt)
    
    elif choice == "3":
        prompt = Prompt.ask(
            "\nEnter prompt",
            default="Explain quantum entanglement in simple terms."
        )
        models = ["gpt-5.2", "claude-opus-4-5", "gemini-2-5-pro", "auto"]
        explorer.compare_models(models, prompt)
    
    elif choice == "4":
        prompt = Prompt.ask(
            "\nEnter prompt",
            default="Write a short poem about artificial intelligence and humanity."
        )
        explorer.test_streaming("gpt-5.2", prompt)


def run_consensus_menu(client: ConcentrateClient):
    """Run the consensus builder experiment."""
    consensus = ConsensusBuilder(client)
    
    questions = [
        "What are the most important factors to consider when designing a scalable web application?",
        "How will artificial intelligence impact the job market over the next 10 years?",
        "What are the key differences between functional and object-oriented programming?",
        "Should social media companies be responsible for content moderation?"
    ]
    
    console.print("\n[bold]Available questions:[/bold]\n")
    for i, q in enumerate(questions, 1):
        console.print(f"{i}. {q}\n")
    
    console.print(f"{len(questions) + 1}. Custom question\n")
    
    choice = Prompt.ask(
        "Select question",
        choices=[str(i) for i in range(1, len(questions) + 2)],
        default="1"
    )
    
    if int(choice) == len(questions) + 1:
        question = Prompt.ask("Enter your question")
    else:
        question = questions[int(choice) - 1]
    
    consensus.find_consensus(question)


def main():
    """Main application loop."""
    display_banner()
    
    # Initialize client
    try:
        client = ConcentrateClient()
        console.print("[green]✓ API client initialized successfully[/green]")
        console.print(f"[dim]API key: {client.auth.api_key[:10]}...[/dim]")
    except ValueError as e:
        console.print(f"\n[red]✗ Configuration error: {e}[/red]")
        console.print("\n[yellow]Setup instructions:[/yellow]")
        console.print("1. Copy .env.example to .env")
        console.print("2. Get your API key from https://app.concentrate.ai")
        console.print("3. Add your key to the .env file")
        return 1
    
    # Main loop
    while True:
        display_menu()
        
        try:
            choice = Prompt.ask(
                "Select an option",
                choices=["1", "2", "3", "4", "5", "6"],
                default="1"
            )
            
            if choice == "1":
                run_debate_menu(client)
            elif choice == "2":
                run_parameter_menu(client)
            elif choice == "3":
                run_consensus_menu(client)
            elif choice == "4":
                run_quick_test(client)
            elif choice == "5":
                show_usage_stats(client)
            elif choice == "6":
                console.print("\n[cyan]Thanks for using Concentrate AI Explorer![/cyan]")
                show_usage_stats(client)
                break
            
            # Ask if user wants to continue
            if choice != "6":
                console.print("\n")
                if not Confirm.ask("Return to main menu?", default=True):
                    console.print("\n[cyan]Thanks for using Concentrate AI Explorer![/cyan]")
                    show_usage_stats(client)
                    break
        
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Interrupted by user[/yellow]")
            show_usage_stats(client)
            break
        except Exception as e:
            console.print(f"\n[red]Unexpected error: {e}[/red]")
            if not Confirm.ask("Continue?", default=True):
                break
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
