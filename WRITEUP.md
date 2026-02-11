# Project Writeup

**Author:** Amar Nagargoje

---

## Overview

This project explores the Concentrate AI API that demonstrates multiple LLM providers, various API parameters, and real-world use cases.

## What I Built

### 1. **AI Debate System** 
Two different AI models (GPT-5.2 and Claude Opus 4.5) debate opposing sides of a topic, taking turns and building on each other's arguments across multiple rounds. After the debate, Gemini acts as an impartial judge using chain-of-thought analysis to determine the winner.

**Key Features:**
- Multi-turn conversation handling
- Context preservation across rounds
- Different model personalities in action
- Temperature tuning for argumentative but logical responses
- AI Judge (Gemini) with chain-of-thought evaluation
- Comprehensive winner analysis with justification

### 2. **Parameter Explorer**
A testing suite that systematically explores how different API parameters affect model outputs.

**Tests Include:**
- Temperature effects (0.0 to 2.0)
- Token limit enforcement
- Model comparison (GPT, Claude, Gemini, Auto)
- Streaming vs non-streaming responses

### 3. **Multi-Model Consensus Builder**
Sends the same question to multiple AI providers and synthesizes their responses to find consensus or highlight differences.

**Use Cases:**
- Getting balanced perspectives on complex questions
- Comparing model performance and response quality
- Factual accuracy verification
- Understanding provider differences

### 4. **Comprehensive Test Suite**
Automated testing script that exercises the API extensively and generates detailed reports.

**Tests:**
- Basic requests
- Multiple providers
- Parameter variations
- Error handling
- Streaming
- Multi-turn conversations

## What Worked Well

### API Strengths

1. **Unified Interface**
   - The single endpoint for all providers is excellent
   - No need to learn different request formats for OpenAI vs Anthropic vs Google
   - Makes multi-provider comparison trivial

2. **Model Routing**
   - The `model: "auto"` feature is powerful
   - Automatic provider selection based on performance/cost
   - Great for production use cases where you want optimization without manual selection

3. **Streaming Support**
   - Streaming works smoothly with Server-Sent Events
   - Easy to implement progressive UI updates
   - Good for user experience in interactive apps

4. **Parameter Consistency**
   - Temperature, max_tokens, top_p work consistently across providers
   - Don't need to worry about provider-specific quirks


## What Didn't Work / Issues Encountered

### API Friction Points

1. **Model Names**
   - Not entirely clear what models are available beyond the examples
   - Would be helpful to have a `/v1/models` endpoint to list available models
   - No way to discover model capabilities programmatically

2. **Rate Limiting**
   - No information in docs about rate limits
   - No rate limit headers in responses (X-RateLimit-Remaining, etc.)
   - Had to add manual delays to avoid issues

3. **Streaming Format**
   - The streaming delta format requires careful parsing
   - Need to navigate nested structure: `output[0].content[0].text`
   - Would prefer flatter structure or helper methods

## Technical Challenges

### Challenge 1: Streaming Parsing
**Problem:** Extracting text from streaming chunks required navigating a deeply nested structure.

**Solution:** Created helper method in client to extract deltas, but the format could be simpler.

### Challenge 2: Multi-Turn Conversations
**Problem:** Not immediately clear how to format conversation history.

**Solution:** Created `create_messages()` helper, but better docs would help.

## Code Quality

The project demonstrates:
- Clean API client abstraction
- Comprehensive error handling
- Usage tracking
- Rich terminal UI
- Modular design
- Type hints and docstrings
- Test coverage

## How to Run

```bash
# Setup
./setup.sh

# Add API key to .env
echo "CONCENTRATE_API_KEY=your_key_here" > .env

# Run main app
python main.py

# Or run individual modules
python debate.py
python parameter_explorer.py
python consensus.py
python test_suite.py
```
