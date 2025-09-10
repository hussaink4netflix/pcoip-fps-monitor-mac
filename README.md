# PCoIP FPS Research Monitor with CPU Usage & GPU/CPU Offload Detection

A comprehensive performance monitoring tool for testing GPU optimization with PCoIP Ultra when using a Mac client to remote into a Linux machine. Now includes real-time CPU monitoring and detection of GPU vs CPU offload modes from PCoIP logs.

## Features

- **Real-time Performance Dashboard**: Monitor CPU, GPU, memory, and network metrics
- **Frame Rate Analysis**: Track framerate consistency and detect dropped frames  
- **🎯 NEW: CPU Usage Monitoring**: Real-time CPU usage tracking with performance zones
- **🎯 NEW: GPU/CPU Offload Detection**: Automatically detect and display current offload mode from PCoIP logs
- **GPU Optimization Monitoring**: Verify PCoIP Ultra GPU acceleration is working
- **Network Performance**: Monitor bandwidth usage and packet statistics
- **Frame Timing**: Detect actual frame updates and measure timing consistency
- **Beautiful Terminal UI**: Rich, real-time dashboard with color-coded metrics
- **Live Trend Visualization**: Real-time linear charts showing FPS, latency, CPU, and network trends
- **Automated Analysis**: 10-minute periodic reports with inconsistency detection
- **Performance Insights**: Advanced analytics with stability scores and trend analysis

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

### FPS Research Monitor (Recommended)

For comprehensive monitoring with CPU usage and offload mode detection:
```bash
./start_fps_research.sh
```

This launches the enhanced FPS research monitor with:
- Real-time FPS and latency monitoring
- CPU usage tracking with performance zones
- GPU vs CPU offload mode detection from PCoIP logs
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

### GPU/CPU Offload Mode
- **GPU Offload**: Server-side GPU encoding (optimal for performance)
- **CPU Offload**: Server-side CPU encoding (fallback mode)
- **Detection**: Automatically parsed from PCoIP client logs

### PCoIP Performance
- **Frame Rate**: Real-time FPS monitoring
- **Latency**: Network round-trip time
- **Frame Consistency**: Stability score (0-100%, higher is better)

### PCoIP Ultra Indicators

Look for these signs that GPU optimization is working:

1. **Offload Mode**: Monitor should show "GPU Offload" ✅
2. **Performance Metrics**:
   - Lower CPU usage on host
   - Higher GPU usage on host  
   - Improved frame consistency
   - Reduced network bandwidth usage
   - Lower latency

## Troubleshooting

### Common Issues

**1. Shows "CPU Offload" instead of "GPU Offload"**
- Verify Linux host has NVENC-capable NVIDIA GPU
- Check `pcoip_ultra = 2` in `/etc/pcoip-agent/pcoip-agent.conf`
- Restart PCoIP agent: `sudo systemctl restart pcoip-agent`
- Disconnect and reconnect PCoIP session
- Verify network is LAN-only (GPU acceleration disabled over WAN)

**2. "Module not found: psutil"**
```bash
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
- Offload mode detection parses PCoIP client logs in real-time
- Frame detection uses screen capture and change detection algorithms
- GPU monitoring may require elevated privileges on macOS
- Long-running PCoIP sessions may be "locked" to initial offload mode

## Version History

- **v1.0**: Initial release with basic monitoring
- **v1.1**: Added frame detection and PCoIP window detection
- **v1.2**: Enhanced GPU monitoring and real-time dashboard
- **v2.0**: Added live trending with charts and 10-minute analysis
- **v2.1**: 🎯 Added CPU usage monitoring and GPU/CPU offload detection
