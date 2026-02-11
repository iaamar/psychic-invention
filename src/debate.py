"""
AI Debate Module
Two AI models debate a topic, taking turns and building on each other's arguments.
Configuration-driven with YAML config file.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "config"))

from concentrate_client import ConcentrateClient
from config_loader import Config
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.live import Live
from rich.spinner import Spinner
from rich.text import Text
import time

config = Config()
console = Console()


class AIDebate:
    """Orchestrate a debate between two AI models."""
    
    def __init__(self, client: ConcentrateClient):
        self.client = client
    
    def run_debate(
        self,
        topic: str,
        model1: str,
        model1_position: str,
        model2: str,
        model2_position: str,
        rounds: int = 3
    ):
        """
        Run a debate between two models.
        
        Args:
            topic: The debate topic
            model1: First model name
            model1_position: Position for model 1 (e.g., "for", "pro")
            model2: Second model name
            model2_position: Position for model 2 (e.g., "against", "con")
            rounds: Number of debate rounds
        """
        console.print("\n")
        console.print(Panel.fit(
            f"[bold cyan]AI Debate: {topic}[/bold cyan]\n\n"
            f"[yellow]{model1}[/yellow] - {model1_position}\n"
            f"[green]{model2}[/green] - {model2_position}\n\n"
            f"Rounds: {rounds}",
            border_style="cyan"
        ))
        
        # Conversation history for each model
        history1 = []
        history2 = []
        
        # Opening statement from Model 1
        console.print(f"\n[bold yellow]Round 1 - {model1} Opening Statement[/bold yellow]")
        opening1 = self._get_opening_statement(
            model1, topic, model1_position, is_first=True
        )
        history1.append(opening1)
        self._display_response(opening1, model1, "yellow")
        
        # Opening statement from Model 2
        console.print(f"\n[bold green]Round 1 - {model2} Opening Statement[/bold green]")
        opening2 = self._get_opening_statement(
            model2, topic, model2_position, is_first=False, opponent_statement=opening1
        )
        history2.append(opening2)
        self._display_response(opening2, model2, "green")
        
        # Debate rounds
        for round_num in range(2, rounds + 1):
            # Model 1 responds
            console.print(f"\n[bold yellow]Round {round_num} - {model1} Response[/bold yellow]")
            response1 = self._get_rebuttal(
                model1, topic, model1_position, history1, history2[-1]
            )
            history1.append(response1)
            self._display_response(response1, model1, "yellow")
            
            time.sleep(1)  # Small delay for readability
            
            # Model 2 responds
            console.print(f"\n[bold green]Round {round_num} - {model2} Response[/bold green]")
            response2 = self._get_rebuttal(
                model2, topic, model2_position, history2, history1[-1]
            )
            history2.append(response2)
            self._display_response(response2, model2, "green")
            
            time.sleep(1)
        
        # Summary
        console.print("\n[bold cyan]Debate Complete![/bold cyan]")
        
        # Judge the debate
        self._judge_debate(topic, model1, model1_position, model2, model2_position, history1, history2)
        
        self._show_stats()
    
    def _get_opening_statement(
        self,
        model: str,
        topic: str,
        position: str,
        is_first: bool,
        opponent_statement: str = None
    ) -> str:
        """Get opening statement from a model using config."""
        # Get model-specific config
        model_key = self._get_model_key(model)
        temperature = config.get(f"models.{model_key}.debate.temperature", 0.8)
        max_tokens = config.get(f"models.{model_key}.debate.max_tokens", 300)
        
        # Format prompt from template
        if is_first:
            prompt = config.format_prompt(
                "debate_opening_first",
                topic=topic,
                position=position
            )
        else:
            prompt = config.format_prompt(
                "debate_opening_second",
                topic=topic,
                position=position,
                opponent_statement=opponent_statement
            )
        
        try:
            response = self.client.create_response(
                model=model,
                input_text=prompt,
                temperature=temperature,
                max_output_tokens=max_tokens
            )
            return self.client.extract_text(response)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return f"[Error generating response: {e}]"
    
    def _get_rebuttal(
        self,
        model: str,
        topic: str,
        position: str,
        own_history: list,
        opponent_last: str
    ) -> str:
        """Get rebuttal from a model using config."""
        # Get model-specific config
        model_key = self._get_model_key(model)
        temperature = config.get(f"models.{model_key}.debate.temperature", 0.8)
        max_tokens = config.get(f"models.{model_key}.debate.max_tokens", 300)
        
        # Build context from debate history
        history_context = "\n\n".join([f"Your previous argument: {arg}" for arg in own_history[-2:]])
        
        # Format prompt from template
        prompt = config.format_prompt(
            "debate_rebuttal",
            topic=topic,
            position=position,
            history_context=history_context,
            opponent_last=opponent_last
        )
        
        try:
            response = self.client.create_response(
                model=model,
                input_text=prompt,
                temperature=temperature,
                max_output_tokens=max_tokens
            )
            return self.client.extract_text(response)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return f"[Error generating response: {e}]"
    
    def _judge_debate(self, topic: str, model1: str, pos1: str, model2: str, pos2: str, history1: list, history2: list):
        """Judge the debate using Gemini with chain-of-thought analysis."""
        console.print("\n[bold magenta]═══ JUDGE'S ANALYSIS ═══[/bold magenta]\n")
        console.print("[dim]Judge: Gemini evaluating the debate...[/dim]\n")
        
        # Build debate transcript
        transcript = f"Debater 1 ({model1}) - Position: {pos1}\n\n"
        for i, arg in enumerate(history1, 1):
            transcript += f"Round {i}: {arg}\n\n"
        
        transcript += f"\nDebater 2 ({model2}) - Position: {pos2}\n\n"
        for i, arg in enumerate(history2, 1):
            transcript += f"Round {i}: {arg}\n\n"
        
        # Judge prompt with chain-of-thought
        judge_prompt = config.format_prompt(
            "debate_judge",
            topic=topic,
            debater1=model1,
            position1=pos1,
            debater2=model2,
            position2=pos2,
            transcript=transcript
        )
        
        try:
            response = self.client.create_response(
                model="gemini-2-5-pro",
                input_text=judge_prompt,
                temperature=0.3,
                max_output_tokens=500
            )
            analysis = self.client.extract_text(response)
            
            # Display analysis
            console.print(Panel(
                analysis,
                title="[bold magenta]🏆 Judge's Verdict[/bold magenta]",
                border_style="magenta",
                padding=(1, 2)
            ))
            
        except Exception as e:
            console.print(f"[red]Error getting judge's analysis: {e}[/red]")
    
    def _get_model_key(self, model_name: str) -> str:
        """Convert model name to config key."""
        model_mapping = {
            "gpt-5.2": "gpt",
            "claude-opus-4-5": "claude",
            "gemini-2-5-pro": "gemini",
            "auto": "auto"
        }
        return model_mapping.get(model_name, "gpt")
    
    def _display_response(self, text: str, model: str, color: str):
        """Display a response with nice formatting."""
        console.print(Panel(
            text,
            border_style=color,
            padding=(1, 2)
        ))
    
    def _show_stats(self):
        """Show API usage statistics."""
        stats = self.client.get_usage_stats()
        console.print(Panel(
            f"[bold]API Usage Statistics[/bold]\n\n"
            f"Total Requests: {stats['requests']}\n"
            f"Total Tokens: {stats['total_tokens']:,}\n"
            f"Input Tokens: {stats['input_tokens']:,}\n"
            f"Output Tokens: {stats['output_tokens']:,}",
            border_style="blue"
        ))


def run_debate_demo():
    """Run a sample debate using configuration."""
    console.print("[bold cyan]AI Debate Demo[/bold cyan]\n")
    
    try:
        client = ConcentrateClient()
        debate = AIDebate(client)
        
        # Load debate topics from config
        topics = config.get_debate_topics()
        
        console.print("Available debate topics:\n")
        for i, topic_data in enumerate(topics, 1):
            console.print(f"{i}. {topic_data['topic']}")
            console.print(f"   Position A: {topic_data['position_a']}")
            console.print(f"   Position B: {topic_data['position_b']}\n")
        
        choice = console.input(f"Select a topic (1-{len(topics)}) or press Enter for default [1]: ").strip()
        topic_idx = int(choice) - 1 if choice else 0
        topic_idx = max(0, min(topic_idx, len(topics) - 1))
        
        topic_data = topics[topic_idx]
        topic = topic_data['topic']
        pos1 = topic_data['position_a']
        pos2 = topic_data['position_b']
        
        # Get model names from config
        model1 = config.get_model_name("gpt")
        model2 = config.get_model_name("claude")
        
        console.print(f"\n[yellow]{model1}[/yellow] will argue for: {pos1}")
        console.print(f"[green]{model2}[/green] will argue for: {pos2}")
        
        # Get default rounds from config
        default_rounds = config.get("debate.default_rounds", 3)
        rounds = console.input(f"\nNumber of rounds [{default_rounds}]: ").strip()
        rounds = int(rounds) if rounds else default_rounds
        
        debate.run_debate(topic, model1, pos1, model2, pos2, rounds)
        
    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        console.print("Make sure to set CONCENTRATE_API_KEY in your .env file")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


if __name__ == "__main__":
    run_debate_demo()
