
#!/bin/bash
# PCoIP FPS Research Monitor Launcher
# Focused on FPS behavior analysis with 30min/1hr milestones

echo "🎯 Starting PCoIP FPS Research Monitor..."
echo "📊 Will generate graphs at 30-minute and 1-hour intervals"

# Navigate to script directory
cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "pcoip_env" ]; then
    echo "🔧 Activating Python virtual environment..."
    source pcoip_env/bin/activate
else
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Check if required modules are available
echo "🔍 Checking dependencies..."
python3 -c "import matplotlib, rich, datetime; print('✅ All dependencies available')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing/updating dependencies..."
    pip install -r requirements.txt
fi

# Run the FPS research monitor
echo "🚀 Launching FPS Research Monitor..."
echo ""
python3 fps_research_monitor.py
