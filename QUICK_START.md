# 🚀 Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- A Concentrate AI API key

## Step 1: Get Your API Key

1. Visit https://app.concentrate.ai
2. Sign up or log in
3. Navigate to **API Keys**
4. Click **Create API Key**
5. Copy your key (starts with `sk-cn`)

## Step 2: Setup (Automatic)

```bash
# Clone/navigate to the project
cd concentrate.ai

# Run the setup script (creates venv, installs dependencies)
./setup.sh

# Activate the virtual environment
source venv/bin/activate
```

## Step 3: Add Your API Key

```bash
# Create .env file with your API key
echo "CONCENTRATE_API_KEY=sk-cn-YOUR-KEY-HERE" > .env
```

Replace `sk-cn-YOUR-KEY-HERE` with your actual API key.

## Step 4: Run the Application

```bash
python src/main.py
```

You'll see an interactive menu with 6 options:

```
1. AI Debate - Watch GPT-5.2 and Claude debate, judged by Gemini
2. Parameter Explorer - Test temperature, tokens, etc.
3. Multi-Model Consensus - Compare 3+ providers
4. Quick Test - Simple single request
5. View Usage Stats - See your token consumption
6. Exit
```

## First Test: Quick Request

From the main menu:
1. Select option `4` (Quick Test)
2. Select a model (try `1` for GPT-5.2)
3. Enter a prompt or press Enter for default
4. Choose streaming (Y/n)
5. Watch the response appear!

## Try the Demo

For a comprehensive showcase of all features:

```bash
python src/demo.py
```

This runs through:
- AI Debate (2 rounds with enhanced prompts + Gemini judge)
- Parameter exploration (temperature effects)
- Multi-model consensus (3 providers)
- Streaming demonstration
- Final statistics

## Manual Setup (If Needed)

If the setup script doesn't work:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "CONCENTRATE_API_KEY=your-key" > .env
```

## Troubleshooting

### "API key required" Error
Make sure your `.env` file exists and contains:
```
CONCENTRATE_API_KEY=sk-cn-your-actual-key
```

### Import Errors
Activate the virtual environment:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Denied on setup.sh
Make it executable:
```bash
chmod +x setup.sh
```

## What to Try First

### 1. Quick Test (Easiest)
```bash
python src/main.py
# Select option 4
```

### 2. AI Debate (Most Fun)
```bash
python src/main.py
# Select option 1
# Watch GPT-5.2 and Claude debate
# Gemini judges the winner with detailed analysis
```

### 3. Parameter Explorer (Most Educational)
```bash
python src/main.py
# Select option 2
# See how temperature affects creativity
```

### 4. Full Demo (Most Comprehensive)
```bash
python src/demo.py
# Sit back and watch all features
```

## Key Commands

```bash
# Run main menu (recommended)
python src/main.py

# Run full demo
python src/demo.py

# Run individual modules (alternative)
cd src
python debate.py
python parameter_explorer.py
python consensus.py
python test_suite.py
```

## Next Steps

1. ✅ Run the demo to see all features
2. ✅ Try the AI debate with judge evaluation
3. ✅ Explore how temperature affects outputs
4. ✅ Compare different model providers
5. ✅ Check WRITEUP.md for insights and learnings


## Features

### Advanced Prompt Engineering
All prompts now include:
- ✅ **Chain-of-Thought Reasoning** - Step-by-step thinking
- ✅ **Structured Analysis** - Multi-stage problem decomposition
- ✅ **Response Limits** - Concise outputs (100 words, 2 lines)
- ✅ **Strategic Frameworks** - Debate tactics and synthesis methods

### Optimized API Structure
- ✅ **67% Fewer Files** - From 9 files → 3 files
- ✅ **Consolidated Core** - All utilities in one place
- ✅ **Easier Maintenance** - Cleaner imports and structure
- ✅ **Same Performance** - All functionality preserved


## Common Use Cases

### Test a Simple Prompt
```bash
python src/main.py
# Select 4 (Quick Test)
# Enter your prompt
```

### Run AI Debate
```bash
python src/main.py
# Select 1 (AI Debate)
# Choose a topic
# Watch the debate unfold
# See Gemini's judge analysis and winner declaration
```

### Compare Models
```bash
python src/main.py
# Select 2 (Parameter Explorer)
# Test different configurations
```

### Get Consensus Answer
```bash
python src/main.py
# Select 3 (Multi-Model Consensus)
# Enter a question
# See responses from 3 providers
```
## You're Ready! 🎉

That's it! You're now ready to explore the Concentrate AI API with enhanced prompts and optimized structure.

Start with:
```bash
python src/demo.py
```

Then explore the interactive menu:
```bash
python src/main.py
```

Have fun! 🚀
