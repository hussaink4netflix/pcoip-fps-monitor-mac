# PCoIP FPS Research Monitor with CPU Usage

A comprehensive cross-platform performance monitoring tool for testing PCoIP Ultra performance. Works on **macOS**, **Windows**, and **Linux** with automatic log detection. Now includes real-time CPU monitoring and FPS analysis.

## Features

- **🌍 Cross-Platform Support**: Works on macOS, Windows, and Linux with automatic log detection
- **🔍 Smart Log Detection**: Automatically finds PCoIP client logs on any supported platform
- **Real-time Performance Dashboard**: Monitor CPU, GPU, memory, and network metrics
- **Frame Rate Analysis**: Track framerate consistency and detect dropped frames  
- **🎯 CPU Usage Monitoring**: Real-time CPU usage tracking with performance zones
- **GPU Optimization Monitoring**: Verify PCoIP Ultra GPU acceleration is working
- **Network Performance**: Monitor bandwidth usage and packet statistics
- **Frame Timing**: Detect actual frame updates and measure timing consistency
- **Beautiful Terminal UI**: Rich, real-time dashboard with color-coded metrics
- **Live Trend Visualization**: Real-time linear charts showing FPS, latency, CPU, and network trends
- **Automated Analysis**: 10-minute periodic reports with inconsistency detection
- **Performance Insights**: Advanced analytics with stability scores and trend analysis

## Prerequisites

### Client Requirements (Any Platform)
- **macOS**: macOS 10.15+ with Apple Silicon (M1/M2/M3) or Intel CPU with AVX2 support
- **Windows**: Windows 10/11 with 64-bit architecture
- **Linux**: Ubuntu 18.04+, CentOS 7+, or equivalent distribution
- **PCoIP Client**: HP Anyware (formerly Teradici) PCoIP Software Client
- **Python**: Python 3.8 or later
- **Admin privileges**: Recommended for complete system monitoring

### Host Requirements (Any Platform)
- PCoIP Graphics Agent for Linux/Windows 19.08.0 or later
- For GPU acceleration: NVIDIA graphics card with NVENC support
- CPU with AVX2 instruction set support (Intel/AMD)

## Installation

### Quick Start (Any Platform)

1. **Download/Clone this repository**:
```bash
git clone https://github.com/hussaink4netflix/pcoip-fps-monitor.git
cd pcoip-fps-monitor
```

2. **Run the cross-platform launcher**:
```bash
# All platforms - automatically sets up environment
python3 start_fps_research.py

# Or on Windows
python start_fps_research.py
```

The launcher will automatically:
- ✅ Create a virtual environment
- ✅ Install all dependencies
- ✅ Detect your platform and PCoIP log location
- ✅ Start the monitor

### Manual Installation

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv pcoip_env

# Activate virtual environment
# On macOS/Linux:
source pcoip_env/bin/activate
# On Windows:
pcoip_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Mac Client Configuration

1. **Verify AVX2 Support**:
   ```bash
   sysctl -a | grep machdep.cpu.leaf7_features
   # Should show AVX2 support
   ```

## Usage

### FPS Research Monitor (Recommended)

#### Cross-Platform Usage:

```bash
# Easy start - works on all platforms
python3 start_fps_research.py

# Check platform compatibility first
python3 fps_research_monitor.py --check-platform

# Use custom PCoIP log directory
python3 fps_research_monitor.py --log-dir /path/to/pcoip/logs

# Advanced: Direct execution (after manual setup)
python3 fps_research_monitor.py
```

#### Platform-Specific Examples:

**macOS:**
```bash
# Auto-detects: ~/Library/Logs/Teradici/PCoIPClient
python3 start_fps_research.py
```

**Windows:**
```cmd
# Auto-detects: %LOCALAPPDATA%\Teradici\PCoIPClient\logs
python start_fps_research.py
```

**Linux:**
```bash
# Auto-detects: ~/.local/share/Teradici/PCoIPClient/logs
python3 start_fps_research.py
```

This launches the enhanced FPS research monitor with:
- 🌍 **Cross-platform compatibility** (auto-detects your OS)
- 🔍 **Smart log detection** (finds PCoIP logs automatically)
- Real-time FPS and latency monitoring
- CPU usage tracking with performance zones
- Live trend charts (FPS, latency, CPU usage)
- 10-minute automated performance analysis
- Advanced inconsistency detection

## Understanding the Metrics

### System Performance
- **CPU Usage**: Overall processor utilization with performance zones:
  - 🟢 Low (0-30%): Optimal performance
  - 🟡 Moderate (30-60%): Good performance
  - 🟠 High (60-80%): Potential bottleneck
  - 🔴 Critical (80-100%): Performance issues likely

### PCoIP Performance
- **Frame Rate**: Real-time FPS monitoring
- **Latency**: Network round-trip time
- **Frame Consistency**: Stability score (0-100%, higher is better)

### PCoIP Ultra Indicators

Look for these signs that GPU optimization is working:

1. **Performance Metrics**:
   - Lower CPU usage on host
   - Higher GPU usage on host  
   - Improved frame consistency
   - Reduced network bandwidth usage
   - Lower latency

## Troubleshooting

### Common Issues

**1. PCoIP logs not found**
```bash
# Check where the program is looking
python3 fps_research_monitor.py --check-platform

# Specify custom location if needed
python3 fps_research_monitor.py --log-dir /your/custom/path
```

**2. "Module not found: psutil"**
```bash
# Use the cross-platform launcher (recommended)
python3 start_fps_research.py

# Or manual fix:
source pcoip_env/bin/activate
pip install -r requirements.txt
```

**3. Virtual environment issues**
```bash
rm -rf pcoip_env
python3 -m venv pcoip_env
source pcoip_env/bin/activate
pip install -r requirements.txt
```

## Technical Notes

- CPU monitoring uses `psutil` library for cross-platform compatibility
- Frame detection uses screen capture and change detection algorithms
- GPU monitoring may require elevated privileges on macOS
- Performance data is collected from PCoIP client logs in real-time

## Version History

- **v1.0**: Initial release with basic monitoring
- **v1.1**: Added frame detection and PCoIP window detection
- **v1.2**: Enhanced GPU monitoring and real-time dashboard
- **v2.0**: Added live trending with charts and 10-minute analysis
- **v2.1**: 🎯 Added CPU usage monitoring and performance analysis
