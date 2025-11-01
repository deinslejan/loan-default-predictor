# Ollama Installation Guide

## Why Ollama?
Ollama allows you to run AI models locally on your machine for free, with complete privacy. Perfect for this project!

## Installation Steps

### Option 1: Direct Download (Easiest)
1. Go to: https://ollama.com/download/windows
2. Download the installer
3. Run it and follow the prompts
4. Ollama will run in the background automatically

### Option 2: Using winget
```powershell
# Run in PowerShell as Administrator
winget install Ollama.Ollama
```

### Option 3: Using Chocolatey
```powershell
# Run in PowerShell as Administrator
choco install ollama
```

## After Installation

### 1. Verify Ollama is running
```powershell
ollama --version
```

### 2. Pull a small, fast model for loan explanations
```powershell
# Small model (~1GB) - Fast but basic quality
ollama pull llama3.2:1b

# OR Medium model (~5GB) - Better quality
ollama pull llama3.2:3b
```

### 3. Test it
```powershell
ollama run llama3.2:1b "Hello, explain this briefly"
```

### 4. Restart the Streamlit app
The app will automatically detect Ollama and use it!

## What Models to Use

| Model | Size | Speed | Quality | Recommended For |
|-------|------|-------|---------|----------------|
| llama3.2:1b | ~1GB | Fast | Basic | Testing, low-end PCs |
| llama3.2:3b | ~5GB | Medium | Good | **Recommended** |
| llama3.1:8b | ~8GB | Slower | Excellent | High-end PCs |

## Troubleshooting

### "Ollama not found"
- Make sure Ollama is installed and running
- Restart your terminal/PowerShell
- Check if Ollama is in your PATH: `where.exe ollama`

### "Model not found"
- Pull the model first: `ollama pull llama3.2:1b`
- List installed models: `ollama list`

### "Connection refused"
- Ollama service might not be running
- Start it: `ollama serve` (in a separate terminal)
- Or restart Ollama from Windows Services

### Performance is slow
- Use a smaller model (1b instead of 3b)
- Close other applications
- Consider using Gemini API instead (cloud-based, faster)

## Checking Status

```powershell
# List installed models
ollama list

# Check if service is running
Get-Process ollama

# View Ollama logs
# Check: C:\Users\YourUsername\.ollama\logs\
```

## Uninstalling

If you want to remove Ollama later:
```powershell
winget uninstall Ollama.Ollama
# Or use Windows "Add or Remove Programs"
```

## Next Steps

1. Install Ollama using one of the methods above
2. Pull the `llama3.2:1b` or `llama3.2:3b` model
3. Restart the Streamlit app
4. The app will show "🦙 Ollama: Available" in the AI settings
5. Make a prediction and check the AI Explanation tab!
