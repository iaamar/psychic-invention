"""
Multi-Model Consensus Module
Get the same question answered by multiple models and analyze consensus.
Configuration-driven with YAML config file.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "config"))

from concentrate_client import ConcentrateClient
from config_loader import Config
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
import time

config = Config()
console = Console()


class ConsensusBuilder:
    """Get consensus across multiple AI models."""
    
    def __init__(self, client: ConcentrateClient):
        self.client = client
    
    def find_consensus(
        self,
        question: str,
        models: list = None,
        temperature: float = None
    ):
        """
        Ask the same question to multiple models and analyze responses.
        
        Args:
            question: Question to ask all models
            models: List of model names (uses config defaults if None)
            temperature: Temperature for generation (uses config if None)
        """
        if models is None:
            # Get default models from config
            models = [
                config.get_model_name("gpt"),
                config.get_model_name("claude"),
                config.get_model_name("gemini")
            ]
        
        if temperature is None:
            temperature = config.get_temperature("consensus")
        
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]Multi-Model Consensus[/bold cyan]\n\n"
            f"Question: [yellow]{question}[/yellow]\n"
            f"Models: {', '.join(models)}\n"
            f"Temperature: {temperature}",
            border_style="cyan"
        ))
        
        responses = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Querying models...", total=len(models))
            
            for model in models:
                progress.update(task, description=f"[cyan]Querying {model}...")
                
                try:
                    start_time = time.time()
                    # Get max tokens from config
                    max_tokens = config.get_max_tokens("consensus")
                    
                    response = self.client.create_response(
                        model=model,
                        input_text=question,
                        temperature=temperature,
                        max_output_tokens=max_tokens
                    )
                    elapsed = time.time() - start_time
                    
                    text = self.client.extract_text(response)
                    usage = response.get("usage", {})
                    actual_model = response.get("model", model)
                    
                    responses.append({
                        "requested_model": model,
                        "actual_model": actual_model,
                        "text": text,
                        "elapsed": elapsed,
                        "tokens": usage.get("output_tokens", 0),
                        "total_tokens": usage.get("total_tokens", 0)
                    })
                except Exception as e:
                    responses.append({
                        "requested_model": model,
                        "actual_model": model,
                        "text": f"[Error: {e}]",
                        "elapsed": 0,
                        "tokens": 0,
                        "total_tokens": 0
                    })
                
                progress.advance(task)
                time.sleep(0.5)  # Avoid rate limits
        
        # Display individual responses
        console.print("\n[bold]Individual Model Responses:[/bold]\n")
        for i, resp in enumerate(responses, 1):
            model_info = resp["requested_model"]
            if resp["requested_model"] != resp["actual_model"]:
                model_info += f" → [dim]{resp['actual_model']}[/dim]"
            
            console.print(f"[bold green]{i}. {model_info}[/bold green]")
            console.print(f"   [dim]Time: {resp['elapsed']:.2f}s | Tokens: {resp['tokens']}[/dim]")
            console.print(Panel(resp["text"], border_style="green", padding=(1, 2)))
            console.print()
        
        # Create comparison table
        self._display_comparison_table(responses)
        
        # Generate synthesis
        self._generate_synthesis(question, responses)
    
    def _display_comparison_table(self, responses: list):
        """Display a comparison table of model performance."""
        table = Table(title="Model Performance Comparison", show_header=True)
        table.add_column("Model", style="cyan")
        table.add_column("Time (s)", justify="right", style="yellow")
        table.add_column("Tokens", justify="right", style="magenta")
        table.add_column("Length (chars)", justify="right", style="green")
        
        for resp in responses:
            model_name = resp["requested_model"]
            if resp["requested_model"] != resp["actual_model"]:
                model_name += " *"
            
            table.add_row(
                model_name,
                f"{resp['elapsed']:.2f}",
                str(resp['tokens']),
                str(len(resp['text']))
            )
        
        console.print(table)
        console.print("[dim]* Model was auto-routed to a different provider[/dim]\n")
    
    def _generate_synthesis(self, question: str, responses: list):
        """Generate a synthesis of all model responses using config."""
        console.print("[bold cyan]Generating Synthesis...[/bold cyan]\n")
        
        # Build model responses context
        model_responses = ""
        for i, resp in enumerate(responses, 1):
            if not resp["text"].startswith("[Error"):
                model_responses += f"Model {i} ({resp['requested_model']}): {resp['text']}\n\n"
        
        # Format prompt from template
        synthesis_prompt = config.format_prompt(
            "consensus_synthesis",
            question=question,
            model_responses=model_responses
        )
        
        # Get synthesis config
        synthesis_model = config.get("consensus.synthesis.model", "gpt-5.2")
        synthesis_temp = config.get("consensus.synthesis.temperature", 0.5)
        synthesis_tokens = config.get("consensus.synthesis.max_tokens", 400)
        
        try:
            response = self.client.create_response(
                model=synthesis_model,
                input_text=synthesis_prompt,
                temperature=synthesis_temp,
                max_output_tokens=synthesis_tokens
            )
            synthesis = self.client.extract_text(response)
            
            console.print(Panel(
                f"[bold]Synthesis & Consensus[/bold]\n\n{synthesis}",
                border_style="cyan",
                padding=(1, 2)
            ))
        except Exception as e:
            console.print(f"[red]Could not generate synthesis: {e}[/red]")
    
    def compare_factual_accuracy(self, questions: list):
        """
        Test multiple models on factual questions.
        
        Args:
            questions: List of factual questions to test
        """
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]Factual Accuracy Comparison[/bold cyan]\n\n"
            "Testing multiple models on factual questions",
            border_style="cyan"
        ))
        
        models = ["gpt-5.2", "claude-opus-4-5", "gemini-2-5-pro"]
        results = {model: [] for model in models}
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task(
                "[cyan]Testing factual questions...",
                total=len(questions) * len(models)
            )
            
            for question in questions:
                for model in models:
                    progress.update(
                        task,
                        description=f"[cyan]Testing {model}: {question[:30]}..."
                    )
                    
                    try:
                        response = self.client.create_response(
                            model=model,
                            input_text=question,
                            temperature=0.1,  # Very low for factual answers
                            max_output_tokens=100
                        )
                        text = self.client.extract_text(response)
                        results[model].append(text)
                    except Exception as e:
                        results[model].append(f"[Error: {e}]")
                    
                    progress.advance(task)
                    time.sleep(0.3)
        
        # Display results
        console.print("\n[bold]Factual Accuracy Results:[/bold]\n")
        for i, question in enumerate(questions):
            console.print(f"[bold yellow]Q{i+1}: {question}[/bold yellow]\n")
            
            for model in models:
                console.print(f"[green]{model}:[/green]")
                console.print(f"  {results[model][i]}\n")
            
            console.print()


def run_consensus_demo():
    """Run consensus building demos."""
    console.print("[bold cyan]Multi-Model Consensus Demo[/bold cyan]\n")
    
    try:
        client = ConcentrateClient()
        consensus = ConsensusBuilder(client)
        
        console.print("Choose a demo:\n")
        console.print("1. Find consensus on a complex question")
        console.print("2. Compare factual accuracy across models")
        
        choice = console.input("\nSelect an option (1-2) or press Enter for default [1]: ").strip()
        
        if not choice or choice == "1":
            # Complex question consensus
            questions = [
                "What are the most important factors to consider when designing a scalable web application?",
                "How will artificial intelligence impact the job market over the next 10 years?",
                "What are the key differences between functional and object-oriented programming?",
                "Should social media companies be responsible for content moderation?"
            ]
            
            console.print("\nAvailable questions:\n")
            for i, q in enumerate(questions, 1):
                console.print(f"{i}. {q}")
            
            q_choice = console.input("\nSelect a question (1-4) or press Enter for default [1]: ").strip()
            q_idx = int(q_choice) - 1 if q_choice else 0
            q_idx = max(0, min(q_idx, len(questions) - 1))
            
            question = questions[q_idx]
            consensus.find_consensus(question)
        
        elif choice == "2":
            # Factual accuracy comparison
            factual_questions = [
                "What is the capital of Australia?",
                "In what year did World War II end?",
                "What is the speed of light in meters per second?"
            ]
            consensus.compare_factual_accuracy(factual_questions)
        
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
    run_consensus_demo()
