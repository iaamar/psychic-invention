"""
Automated Test Suite for Concentrate AI API
Runs comprehensive tests to explore API capabilities and document findings.
"""

from concentrate_client import ConcentrateClient
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
import time
import json
from datetime import datetime


console = Console()


class APITester:
    """Comprehensive API testing suite."""
    
    def __init__(self, client: ConcentrateClient):
        self.client = client
        self.test_results = []
        self.errors = []
    
    def run_all_tests(self):
        """Run complete test suite."""
        console.print("\n[bold cyan]Starting Comprehensive API Test Suite[/bold cyan]\n")
        console.print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        tests = [
            ("Basic Request Test", self.test_basic_request),
            ("Multiple Model Test", self.test_multiple_models),
            ("Temperature Variation Test", self.test_temperature_variation),
            ("Token Limits Test", self.test_token_limits),
            ("Streaming Test", self.test_streaming),
            ("Multi-turn Conversation Test", self.test_multi_turn),
            ("Auto Routing Test", self.test_auto_routing),
            ("Error Handling Test", self.test_error_handling),
        ]
        
        for test_name, test_func in tests:
            console.print(f"\n[bold yellow]Running: {test_name}[/bold yellow]")
            try:
                test_func()
                console.print(f"[green]✓ {test_name} completed[/green]")
            except Exception as e:
                console.print(f"[red]✗ {test_name} failed: {e}[/red]")
                self.errors.append({"test": test_name, "error": str(e)})
            
            time.sleep(1)  # Delay between tests
        
        # Generate report
        self.generate_report()
    
    def test_basic_request(self):
        """Test basic API request."""
        response = self.client.create_response(
            model="gpt-5.2",
            input_text="What is the capital of France?",
            max_output_tokens=50
        )
        
        text = self.client.extract_text(response)
        usage = response.get("usage", {})
        
        self.test_results.append({
            "test": "Basic Request",
            "model": "gpt-5.2",
            "status": "success",
            "response_length": len(text),
            "tokens": usage.get("total_tokens", 0),
            "has_output": len(text) > 0
        })
        
        console.print(f"  Response: {text[:100]}...")
        console.print(f"  Tokens: {usage.get('total_tokens', 0)}")
    
    def test_multiple_models(self):
        """Test different model providers."""
        models = ["gpt-5.2", "claude-opus-4-5", "gemini-2-5-pro"]
        prompt = "Explain recursion in one sentence."
        
        results = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("  Testing models...", total=len(models))
            
            for model in models:
                start_time = time.time()
                try:
                    response = self.client.create_response(
                        model=model,
                        input_text=prompt,
                        temperature=0.5,
                        max_output_tokens=100
                    )
                    elapsed = time.time() - start_time
                    text = self.client.extract_text(response)
                    usage = response.get("usage", {})
                    actual_model = response.get("model", model)
                    
                    result = {
                        "model": model,
                        "actual_model": actual_model,
                        "status": "success",
                        "elapsed": elapsed,
                        "tokens": usage.get("total_tokens", 0),
                        "response_length": len(text)
                    }
                    results.append(result)
                    
                    console.print(f"  {model}: {elapsed:.2f}s, {usage.get('total_tokens', 0)} tokens")
                except Exception as e:
                    results.append({
                        "model": model,
                        "status": "failed",
                        "error": str(e)
                    })
                    console.print(f"  {model}: [red]Failed - {e}[/red]")
                
                progress.advance(task)
                time.sleep(0.5)
        
        self.test_results.append({
            "test": "Multiple Models",
            "results": results
        })
    
    def test_temperature_variation(self):
        """Test temperature parameter effects."""
        temperatures = [0.0, 0.5, 1.0, 1.5]
        prompt = "Complete this sentence: The future of technology is"
        
        results = []
        
        for temp in temperatures:
            try:
                response = self.client.create_response(
                    model="gpt-5.2",
                    input_text=prompt,
                    temperature=temp,
                    max_output_tokens=50
                )
                text = self.client.extract_text(response)
                results.append({
                    "temperature": temp,
                    "response": text[:80],
                    "status": "success"
                })
                console.print(f"  T={temp}: {text[:60]}...")
            except Exception as e:
                results.append({
                    "temperature": temp,
                    "status": "failed",
                    "error": str(e)
                })
        
        self.test_results.append({
            "test": "Temperature Variation",
            "results": results
        })
    
    def test_token_limits(self):
        """Test max_output_tokens parameter."""
        token_limits = [20, 50, 100, 200]
        prompt = "Write a detailed explanation of machine learning."
        
        results = []
        
        for limit in token_limits:
            try:
                response = self.client.create_response(
                    model="gpt-5.2",
                    input_text=prompt,
                    temperature=0.7,
                    max_output_tokens=limit
                )
                text = self.client.extract_text(response)
                usage = response.get("usage", {})
                actual_tokens = usage.get("output_tokens", 0)
                
                results.append({
                    "max_tokens": limit,
                    "actual_tokens": actual_tokens,
                    "response_length": len(text),
                    "within_limit": actual_tokens <= limit,
                    "status": "success"
                })
                console.print(f"  Limit={limit}: got {actual_tokens} tokens, {len(text)} chars")
            except Exception as e:
                results.append({
                    "max_tokens": limit,
                    "status": "failed",
                    "error": str(e)
                })
        
        self.test_results.append({
            "test": "Token Limits",
            "results": results
        })
    
    def test_streaming(self):
        """Test streaming responses."""
        prompt = "Count from 1 to 10 and explain each number."
        
        chunk_count = 0
        total_chars = 0
        start_time = time.time()
        
        try:
            console.print("  Streaming: ", end="")
            for chunk in self.client.create_response(
                model="gpt-5.2",
                input_text=prompt,
                stream=True,
                max_output_tokens=200
            ):
                chunk_count += 1
                if "output" in chunk:
                    output = chunk["output"]
                    if output and len(output) > 0:
                        content = output[0].get("content", [])
                        if content and len(content) > 0:
                            delta = content[0].get("text", "")
                            total_chars += len(delta)
            
            elapsed = time.time() - start_time
            
            console.print(f"\n  Chunks: {chunk_count}, Chars: {total_chars}, Time: {elapsed:.2f}s")
            
            self.test_results.append({
                "test": "Streaming",
                "status": "success",
                "chunks": chunk_count,
                "total_chars": total_chars,
                "elapsed": elapsed,
                "chars_per_second": total_chars / elapsed if elapsed > 0 else 0
            })
        except Exception as e:
            self.test_results.append({
                "test": "Streaming",
                "status": "failed",
                "error": str(e)
            })
            raise
    
    def test_multi_turn(self):
        """Test multi-turn conversations."""
        messages = self.client.create_messages(
            ("system", "You are a helpful math tutor."),
            ("user", "What is 5 + 3?"),
            ("assistant", "5 + 3 equals 8."),
            ("user", "Now multiply that by 2.")
        )
        
        try:
            response = self.client.create_response(
                model="gpt-5.2",
                input_text=messages,
                temperature=0.3,
                max_output_tokens=100
            )
            
            text = self.client.extract_text(response)
            usage = response.get("usage", {})
            
            console.print(f"  Multi-turn response: {text[:80]}...")
            console.print(f"  Tokens: {usage.get('total_tokens', 0)}")
            
            self.test_results.append({
                "test": "Multi-turn Conversation",
                "status": "success",
                "response": text[:100],
                "tokens": usage.get("total_tokens", 0)
            })
        except Exception as e:
            self.test_results.append({
                "test": "Multi-turn Conversation",
                "status": "failed",
                "error": str(e)
            })
            raise
    
    def test_auto_routing(self):
        """Test auto model routing."""
        prompt = "What is the meaning of life?"
        
        try:
            response = self.client.create_response(
                model="auto",
                input_text=prompt,
                temperature=0.7,
                max_output_tokens=150
            )
            
            text = self.client.extract_text(response)
            actual_model = response.get("model", "unknown")
            usage = response.get("usage", {})
            
            console.print(f"  Auto-routed to: {actual_model}")
            console.print(f"  Tokens: {usage.get('total_tokens', 0)}")
            
            self.test_results.append({
                "test": "Auto Routing",
                "status": "success",
                "routed_to": actual_model,
                "tokens": usage.get("total_tokens", 0)
            })
        except Exception as e:
            self.test_results.append({
                "test": "Auto Routing",
                "status": "failed",
                "error": str(e)
            })
            raise
    
    def test_error_handling(self):
        """Test error handling with invalid requests."""
        test_cases = [
            {
                "name": "Invalid model",
                "model": "nonexistent-model-xyz",
                "input": "test",
                "should_fail": True
            },
            {
                "name": "Extremely high temperature",
                "model": "gpt-5.2",
                "input": "test",
                "temperature": 10.0,
                "should_fail": True
            }
        ]
        
        results = []
        
        for test_case in test_cases:
            try:
                params = {
                    "model": test_case["model"],
                    "input_text": test_case["input"],
                    "max_output_tokens": 50
                }
                if "temperature" in test_case:
                    params["temperature"] = test_case["temperature"]
                
                response = self.client.create_response(**params)
                
                if test_case.get("should_fail"):
                    results.append({
                        "case": test_case["name"],
                        "expected": "error",
                        "actual": "success",
                        "status": "unexpected_success"
                    })
                    console.print(f"  {test_case['name']}: [yellow]Expected to fail but succeeded[/yellow]")
                else:
                    results.append({
                        "case": test_case["name"],
                        "status": "success"
                    })
                    console.print(f"  {test_case['name']}: [green]Success[/green]")
            except Exception as e:
                if test_case.get("should_fail"):
                    results.append({
                        "case": test_case["name"],
                        "expected": "error",
                        "actual": "error",
                        "error": str(e),
                        "status": "expected_error"
                    })
                    console.print(f"  {test_case['name']}: [green]Failed as expected[/green]")
                else:
                    results.append({
                        "case": test_case["name"],
                        "status": "unexpected_error",
                        "error": str(e)
                    })
                    console.print(f"  {test_case['name']}: [red]Unexpected error[/red]")
        
        self.test_results.append({
            "test": "Error Handling",
            "results": results
        })
    
    def generate_report(self):
        """Generate comprehensive test report."""
        console.print("\n" + "="*70)
        console.print("[bold cyan]Test Suite Complete[/bold cyan]")
        console.print("="*70 + "\n")
        
        # Summary statistics
        stats = self.client.get_usage_stats()
        
        summary_table = Table(title="Summary Statistics", show_header=True)
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="yellow", justify="right")
        
        summary_table.add_row("Total Tests", str(len(self.test_results)))
        summary_table.add_row("Errors", str(len(self.errors)))
        summary_table.add_row("API Requests", str(stats['requests']))
        summary_table.add_row("Total Tokens", f"{stats['total_tokens']:,}")
        summary_table.add_row("Input Tokens", f"{stats['input_tokens']:,}")
        summary_table.add_row("Output Tokens", f"{stats['output_tokens']:,}")
        
        console.print(summary_table)
        console.print()
        
        # Errors (if any)
        if self.errors:
            console.print("[bold red]Errors Encountered:[/bold red]\n")
            for error in self.errors:
                console.print(f"  • {error['test']}: {error['error']}")
            console.print()
        
        # Save detailed report
        report_filename = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report = {
            "timestamp": datetime.now().isoformat(),
            "test_results": self.test_results,
            "errors": self.errors,
            "usage_stats": stats
        }
        
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        console.print(f"[green]✓ Detailed report saved to: {report_filename}[/green]\n")


def main():
    """Run the test suite."""
    try:
        client = ConcentrateClient()
        tester = APITester(client)
        tester.run_all_tests()
    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        console.print("Make sure to set CONCENTRATE_API_KEY in your .env file")
    except Exception as e:
        console.print(f"[red]Fatal error: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
