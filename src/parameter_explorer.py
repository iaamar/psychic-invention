"""
Parameter Explorer Module
Explore how different API parameters affect model outputs.
"""

from concentrate_client import ConcentrateClient
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
import time


console = Console()


class ParameterExplorer:
    """Explore different API parameters and their effects."""
    
    def __init__(self, client: ConcentrateClient):
        self.client = client
    
    def explore_temperature(self, model: str, prompt: str, temperatures: list = None):
        """
        Test the same prompt with different temperature values.
        
        Args:
            model: Model to use
            prompt: Prompt to test
            temperatures: List of temperature values to test
        """
        if temperatures is None:
            temperatures = [0.0, 0.5, 1.0, 1.5, 2.0]
        
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]Temperature Exploration[/bold cyan]\n\n"
            f"Model: [yellow]{model}[/yellow]\n"
            f"Prompt: [dim]{prompt[:60]}...[/dim]\n"
            f"Testing temperatures: {temperatures}",
            border_style="cyan"
        ))
        
        results = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Testing temperatures...", total=len(temperatures))
            
            for temp in temperatures:
                progress.update(task, description=f"[cyan]Testing temperature {temp}...")
                
                try:
                    response = self.client.create_response(
                        model=model,
                        input_text=prompt,
                        temperature=temp,
                        max_output_tokens=200
                    )
                    text = self.client.extract_text(response)
                    results.append((temp, text))
                except Exception as e:
                    results.append((temp, f"[Error: {e}]"))
                
                progress.advance(task)
                time.sleep(0.5)  # Small delay to avoid rate limits
        
        # Display results
        console.print("\n[bold]Results:[/bold]\n")
        for temp, text in results:
            console.print(f"[bold yellow]Temperature: {temp}[/bold yellow]")
            console.print(Panel(text, border_style="yellow", padding=(1, 2)))
            console.print()
    
    def explore_max_tokens(self, model: str, prompt: str, token_limits: list = None):
        """
        Test the same prompt with different max token limits.
        
        Args:
            model: Model to use
            prompt: Prompt to test
            token_limits: List of max token values to test
        """
        if token_limits is None:
            token_limits = [50, 100, 200, 500]
        
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]Max Tokens Exploration[/bold cyan]\n\n"
            f"Model: [yellow]{model}[/yellow]\n"
            f"Prompt: [dim]{prompt[:60]}...[/dim]\n"
            f"Testing max tokens: {token_limits}",
            border_style="cyan"
        ))
        
        results = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Testing token limits...", total=len(token_limits))
            
            for max_tokens in token_limits:
                progress.update(task, description=f"[cyan]Testing max tokens: {max_tokens}...")
                
                try:
                    response = self.client.create_response(
                        model=model,
                        input_text=prompt,
                        temperature=0.7,
                        max_output_tokens=max_tokens
                    )
                    text = self.client.extract_text(response)
                    usage = response.get("usage", {})
                    actual_tokens = usage.get("output_tokens", 0)
                    results.append((max_tokens, actual_tokens, text))
                except Exception as e:
                    results.append((max_tokens, 0, f"[Error: {e}]"))
                
                progress.advance(task)
                time.sleep(0.5)
        
        # Display results
        console.print("\n[bold]Results:[/bold]\n")
        for max_tokens, actual_tokens, text in results:
            console.print(f"[bold yellow]Max Tokens: {max_tokens} | Actual: {actual_tokens}[/bold yellow]")
            console.print(Panel(text, border_style="yellow", padding=(1, 2)))
            console.print()
    
    def compare_models(self, models: list, prompt: str):
        """
        Compare the same prompt across different models.
        
        Args:
            models: List of model names to compare
            prompt: Prompt to test
        """
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]Model Comparison[/bold cyan]\n\n"
            f"Prompt: [dim]{prompt[:60]}...[/dim]\n"
            f"Models: {', '.join(models)}",
            border_style="cyan"
        ))
        
        results = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Testing models...", total=len(models))
            
            for model in models:
                progress.update(task, description=f"[cyan]Testing {model}...")
                
                start_time = time.time()
                try:
                    response = self.client.create_response(
                        model=model,
                        input_text=prompt,
                        temperature=0.7,
                        max_output_tokens=250
                    )
                    elapsed = time.time() - start_time
                    text = self.client.extract_text(response)
                    usage = response.get("usage", {})
                    actual_model = response.get("model", model)
                    results.append((model, actual_model, text, elapsed, usage))
                except Exception as e:
                    elapsed = time.time() - start_time
                    results.append((model, model, f"[Error: {e}]", elapsed, {}))
                
                progress.advance(task)
                time.sleep(0.5)
        
        # Display results
        console.print("\n[bold]Results:[/bold]\n")
        for model, actual_model, text, elapsed, usage in results:
            header = f"Model: {model}"
            if model != actual_model:
                header += f" → [dim]{actual_model}[/dim]"
            header += f" | Time: {elapsed:.2f}s | Tokens: {usage.get('output_tokens', 0)}"
            
            console.print(f"[bold green]{header}[/bold green]")
            console.print(Panel(text, border_style="green", padding=(1, 2)))
            console.print()
    
    def test_streaming(self, model: str, prompt: str):
        """
        Test streaming responses.
        
        Args:
            model: Model to use
            prompt: Prompt to test
        """
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]Streaming Test[/bold cyan]\n\n"
            f"Model: [yellow]{model}[/yellow]\n"
            f"Prompt: [dim]{prompt}[/dim]",
            border_style="cyan"
        ))
        
        console.print("\n[bold]Streaming response:[/bold]\n")
        
        try:
            accumulated_text = ""
            chunk_count = 0
            start_time = time.time()
            
            for chunk in self.client.create_response(
                model=model,
                input_text=prompt,
                stream=True,
                temperature=0.7,
                max_output_tokens=300
            ):
                chunk_count += 1
                
                # Use ResponseParser to extract delta consistently
                delta = self.client.response_parser.extract_delta(chunk)
                if delta:
                    console.print(delta, end="", style="yellow")
                    accumulated_text += delta
            
            elapsed = time.time() - start_time
            
            console.print("\n")
            console.print(Panel(
                f"[bold]Streaming Stats[/bold]\n\n"
                f"Chunks received: {chunk_count}\n"
                f"Total characters: {len(accumulated_text)}\n"
                f"Time elapsed: {elapsed:.2f}s\n"
                f"Chars/second: {len(accumulated_text)/elapsed:.1f}" if elapsed > 0 else "Chars/second: N/A",
                border_style="blue"
            ))
            
        except Exception as e:
            console.print(f"\n[red]Error during streaming: {e}[/red]")


def run_parameter_explorer_demo():
    """Run parameter exploration demos."""
    console.print("[bold cyan]Parameter Explorer Demo[/bold cyan]\n")
    
    try:
        client = ConcentrateClient()
        explorer = ParameterExplorer(client)
        
        console.print("What would you like to explore?\n")
        console.print("1. Temperature effects (how randomness affects creativity)")
        console.print("2. Max tokens effects (how length limits affect responses)")
        console.print("3. Model comparison (compare different providers)")
        console.print("4. Streaming response (see real-time generation)")
        
        choice = console.input("\nSelect an option (1-4) or press Enter for all [1]: ").strip()
        
        if not choice or choice == "1":
            # Temperature exploration
            prompt = "Write a creative opening line for a science fiction novel."
            explorer.explore_temperature("gpt-5.2", prompt)
        
        if not choice or choice == "2":
            # Max tokens exploration
            prompt = "Explain the concept of recursion in programming with examples."
            explorer.explore_max_tokens("gpt-5.2", prompt)
        
        if not choice or choice == "3":
            # Model comparison
            prompt = "Explain quantum entanglement in simple terms."
            models = ["gpt-5.2", "claude-opus-4-5", "gemini-2-5-pro", "auto"]
            explorer.compare_models(models, prompt)
        
        if not choice or choice == "4":
            # Streaming test
            prompt = "Write a short poem about artificial intelligence and humanity."
            explorer.test_streaming("gpt-5.2", prompt)
        
        # Show final stats
        stats = client.get_usage_stats()
        console.print("\n")
        console.print(Panel(
            f"[bold]Total API Usage[/bold]\n\n"
            f"Requests: {stats['requests']}\n"
            f"Total Tokens: {stats['total_tokens']:,}\n"
            f"Input Tokens: {stats['input_tokens']:,}\n"
            f"Output Tokens: {stats['output_tokens']:,}",
            border_style="blue"
        ))
        
    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        console.print("Make sure to set CONCENTRATE_API_KEY in your .env file")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


if __name__ == "__main__":
    run_parameter_explorer_demo()
