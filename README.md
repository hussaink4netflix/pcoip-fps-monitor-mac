# PCoIP Ultra Performance Monitor for macOS

A comprehensive performance monitoring tool for testing GPU optimization with PCoIP Ultra when using a Mac client to remote into a Linux machine.

## Features

- **Real-time Performance Dashboard**: Monitor CPU, GPU, memory, and network metrics
- **Frame Rate Analysis**: Track framerate consistency and detect dropped frames  
- **GPU Optimization Monitoring**: Verify PCoIP Ultra GPU acceleration is working
- **Network Performance**: Monitor bandwidth usage and packet statistics
- **Frame Timing**: Detect actual frame updates and measure timing consistency
- **Beautiful Terminal UI**: Rich, real-time dashboard with color-coded metrics
- **🎯 NEW: Live Trend Visualization**: Real-time linear charts showing FPS, latency, CPU, and network trends
- **🎯 NEW: Automated Analysis**: 10-minute periodic reports with inconsistency detection
- **🎯 NEW: Performance Insights**: Advanced analytics with stability scores and trend analysis

## Prerequisites

### Mac Client Requirements
- macOS with Apple Silicon (M1/M2) or Intel CPU with AVX2 support
- PCoIP Software Client for macOS 19.08.0 or later
- Python 3.8 or later
- Admin privileges (recommended for complete GPU monitoring)

### Linux Host Requirements  
- PCoIP Graphics Agent for Linux 19.08.0 or later
- NVIDIA graphics card with NVENC support
- CPU with AVX2 instruction set support

## Installation

1. Clone or download this repository:
```bash
cd /Users/hussaink/Documents/Scripts/Mac_PCoIP_Test
```

2. Install Python dependencies:
```bash
pip3 install -r requirements.txt
```

3. (Optional) For enhanced GPU monitoring, you may need to run with sudo privileges.

## PCoIP Ultra Setup

### Linux Host Configuration

1. **Enable GPU Optimization**:
   Edit `/etc/pcoip-agent/pcoip-agent.conf` and add:
   ```ini
   pcoip_ultra = 2
   ```

2. **Restart PCoIP Agent**:
   ```bash
   sudo systemctl restart pcoip-agent
   ```

3. **Verify GPU Support**:
   ```bash
   nvidia-smi
   # Ensure NVENC support is available
   ```

### Mac Client Configuration

1. **Disable Enhanced A/V Sync** (recommended for PCoIP Ultra):
   ```bash
   defaults write "com.teradici.Teradici PCoIP Client" enable_enhanced_avsync 0
   ```

2. **Verify AVX2 Support**:
   ```bash
   sysctl -a | grep machdep.cpu.leaf7_features
   # Should show AVX2 support
   ```

## Usage

### Basic Monitoring

Run the main performance monitor:
```bash
python3 pcoip_monitor.py
```

This will display a real-time dashboard with:
- System performance (CPU, memory usage)
- GPU performance and optimization status  
- Network traffic statistics
- Frame timing and consistency metrics

### Enhanced Frame Detection

For more accurate frame rate monitoring, run the frame detector:
```bash
python3 frame_detector.py
```

This tool:
- Automatically detects PCoIP client window
- Monitors actual frame updates via screen capture
- Provides precise frame timing measurements

### Live Trending Monitor (NEW!)

For comprehensive monitoring with live trend visualization and automated analysis:
```bash
./start_trending_monitor.sh
```

This launches an integrated monitor with:
- Real-time terminal dashboard
- Live trend charts (FPS, latency, CPU, network)
- 10-minute automated performance analysis
- Advanced inconsistency detection

### Alternative: Individual Monitoring Tools

For basic monitoring without trending, run these tools separately:

```bash
python3 enhanced_monitor.py
```

### Combined Monitoring

For the most comprehensive monitoring, run both tools simultaneously in separate terminal windows.

## Understanding the Metrics

### System Performance
- **CPU Usage**: Overall processor utilization
- **CPU Frequency**: Current processor speed  
- **Memory Usage**: RAM utilization percentage
- **Memory Available**: Free RAM in GB

### GPU Performance
- **GPU Name**: Graphics card model
- **GPU Memory**: Video memory information
- **GPU Usage**: GPU utilization percentage
- **GPU Temperature**: Thermal status (if available)

### Network Performance  
- **Upload/Download**: Network throughput in Mbps
- **Packets Sent/Received**: Network packet statistics
- Real-time bandwidth monitoring for PCoIP traffic

### Frame Performance
- **Frame Consistency**: Stability score (0-100%, higher is better)
- **Frame Jitter**: Frame timing variation in milliseconds
- **Average Frame Time**: Mean time between frames
- **Target FPS**: Calculated frames per second
- **Dropped Frames**: Frames that took significantly longer

### PCoIP Ultra Indicators

Look for these signs that GPU optimization is working:

1. **Codec Indicator**: In the PCoIP client window:
   - **Dark blue dot**: CPU optimization active
   - **Magenta dot**: GPU optimization active ✅

2. **Performance Metrics**:
   - Lower CPU usage on host
   - Higher GPU usage on host  
   - Improved frame consistency
   - Reduced network bandwidth usage
   - Lower latency

## Troubleshooting

### Common Issues

**1. "GPU monitoring requires sudo privileges"**
```bash
sudo python3 pcoip_monitor.py
```

**2. "Quartz/PIL not available" warning**
```bash
pip3 install Pillow PyObjC-framework-Quartz
```

**3. PCoIP window not detected**
- Ensure PCoIP client is running and visible
- Try running frame detector in full-screen monitoring mode

**4. No GPU optimization (no magenta dot)**
- Verify Linux host has NVENC-capable NVIDIA GPU
- Check `pcoip.ultra_gpu_optimization=1` in config
- Restart PCoIP agent after config changes
- Verify network is LAN-only (GPU acceleration disabled over WAN)

### Performance Tips

1. **Network Environment**: Use wired LAN connection for best results
2. **Client Settings**: Disable Enhanced A/V Sync as shown above  
3. **Host GPU**: Ensure latest NVIDIA drivers are installed
4. **Monitoring Impact**: Run monitoring tools on secondary display if possible

## Advanced Usage

### Custom Frame Detection Region

To monitor a specific screen region:
```python
from frame_detector import FrameDetector

detector = FrameDetector()
detector.set_capture_region(x=100, y=100, width=1920, height=1080)
detector.start_monitoring()
```

### Export Performance Data

The monitoring tools collect historical data that can be exported for analysis:
```python
# Access historical metrics
cpu_history = monitor.system_monitor.cpu_history
gpu_history = monitor.system_monitor.gpu_history
network_history = monitor.system_monitor.network_history
```

## Technical Notes

- Frame detection uses screen capture and change detection algorithms
- GPU monitoring may require elevated privileges on macOS
- Network monitoring tracks all system traffic (not just PCoIP)
- Frame timing simulation is used when screen capture is unavailable

## License

This tool is provided for educational and testing purposes. Please ensure compliance with your organization's policies when monitoring system performance.

## Support

For issues related to:
- **PCoIP Ultra setup**: Consult HP Anyware (formerly Teradici) documentation
- **macOS permissions**: Check System Preferences > Security & Privacy
- **Python dependencies**: Verify Python 3.8+ and pip installation
- **Performance issues**: Monitor system resources and network conditions

## Live Trending Features (NEW!)

### Real-time Visualization
- **Linear trend charts**: FPS, latency, CPU usage, and network throughput
- **30-minute history**: Scroll through recent performance data
- **Visual thresholds**: See baseline performance and critical levels
- **Live updates**: Charts refresh every second with new data

### Automated Analysis
- **10-minute intervals**: Comprehensive performance analysis every 10 minutes
- **Inconsistency detection**: Automatic detection of FPS drops, latency spikes, and instability
- **Performance scoring**: Stability and performance metrics with recommendations
- **Detailed reports**: Console output with specific issues and solutions

### Advanced Analytics
- **Trend analysis**: Identify performance patterns over time  
- **Stability scoring**: Quantify FPS consistency and system stability
- **Impact assessment**: Severity scoring for detected issues
- **Predictive insights**: Early warning for potential problems

### Usage Examples

**Start trending monitor:**
```bash
./start_trending_monitor.sh
```

**Features you'll see:**
- Real-time charts showing performance trends
- Terminal dashboard with live system metrics
- 10-minute analysis reports in terminal
- Visual indicators for performance issues

**Interpreting the charts:**
- **Green lines**: Performance within optimal range
- **Yellow/Orange**: Moderate performance issues
- **Red lines**: Critical performance problems
- **Dotted lines**: Baseline and threshold indicators

## Version History

- **v1.0**: Initial release with basic monitoring
- **v1.1**: Added frame detection and PCoIP window detection
- **v1.2**: Enhanced GPU monitoring and real-time dashboard
- **v2.0**: 🎯 Added live trending with charts and 10-minute analysis

