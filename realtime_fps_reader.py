#!/usr/bin/env python3
"""
Real-time PCoIP FPS Reader - Reads actual FPS from PCoIP client logs
This is the TRUE data source that Anyware Health Connection uses!
"""

import os
import re
import time
import glob
from typing import Dict, Optional
from datetime import datetime

class RealTimeFPSReader:
    """Read real-time FPS data from PCoIP client logs"""
    
    def __init__(self):
        self.log_dir = "/Users/hussaink/Library/Logs/Teradici/PCoIPClient"
        self.current_log_file = None
        self.last_position = 0
        self.latest_stats = {
            'fps': 0,  # Primary FPS (frame draws/second)
            'received_frames': 0,  # Received frames/second
            'frame_draws': 0,  # Frame draws/second (same as fps)
            'rendering_latency_ms': 0,  # Rendering latency
            'offload_mode': 'Unknown',  # GPU Offload, CPU Offload, or Unknown
            'timestamp': None,
            'last_updated': None
        }
        
    def find_current_log_file(self) -> Optional[str]:
        """Find the most recent/active PCoIP log file"""
        try:
            # Get all log files from today
            today = datetime.now().strftime("%Y_%m_%d")
            pattern = os.path.join(self.log_dir, f"pcoip_client_{today}*.txt")
            log_files = glob.glob(pattern)
            
            if not log_files:
                # If no files from today, get the most recent file
                pattern = os.path.join(self.log_dir, "pcoip_client_*.txt")
                log_files = glob.glob(pattern)
            
            if log_files:
                # Return the most recently modified file
                return max(log_files, key=os.path.getmtime)
                
        except Exception as e:
            print(f"Error finding log file: {e}")
        
        return None
    
    def parse_fps_line(self, line: str) -> Optional[Dict]:
        """Parse FPS data from a log line"""
        # Look for BufferWidgetDirect performance lines
        if "BufferWidgetDirect" not in line:
            return None
            
        # Extract timestamp
        timestamp_match = re.search(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', line)
        timestamp = timestamp_match.group(1) if timestamp_match else None
        
        # Extract FPS data - prioritize frame draws (actual displayed FPS) over received frames
        received_fps_pattern = r'received frames/second:\s*([\d.]+)'
        draws_fps_pattern = r'frame draws/second:\s*([\d.]+)'
        latency_pattern = r'average rendering latency \(ms\):\s*([\d.]+)'
        
        received_fps_match = re.search(received_fps_pattern, line)
        draws_fps_match = re.search(draws_fps_pattern, line)
        latency_match = re.search(latency_pattern, line)
        
        # Use frame draws/second as primary FPS (actual displayed frames)
        # This matches what Anyware Health Connection shows
        if draws_fps_match:
            try:
                return {
                    'fps': float(draws_fps_match.group(1)),  # Primary FPS = displayed frames
                    'received_frames': float(received_fps_match.group(1)) if received_fps_match else 0,
                    'frame_draws': float(draws_fps_match.group(1)),
                    'rendering_latency_ms': float(latency_match.group(1)) if latency_match else 0,
                    'timestamp': timestamp,
                    'last_updated': time.time()
                }
            except ValueError:
                pass
                
        return None
        
    def detect_initial_offload_mode(self) -> str:
        """Scan the current log file to detect the current offload mode"""
        if not self.current_log_file or not os.path.exists(self.current_log_file):
            return "Unknown"
            
        try:
            with open(self.current_log_file, 'r') as f:
                # Read the last 1000 lines to find recent mode information
                lines = f.readlines()
                recent_lines = lines[-1000:] if len(lines) > 1000 else lines
                
                # Look for PEER encoding mode (this determines GPU vs CPU offload)
                # Priority: Peer indicators are most important for server-side encoding
                for line in reversed(recent_lines):
                    if "Peer is Hardware-based" in line:
                        return "GPU Offload"  # Server using GPU encoding
                    elif "Peer is Software-based" in line:
                        return "CPU Offload"  # Server using CPU encoding
                
                # Then look for other server-side hardware indicators
                for line in reversed(recent_lines):
                    if "NVENC" in line or ("Hardware" in line and "encoder" in line):
                        return "GPU Offload"
                            
        except Exception as e:
            print(f"Error detecting offload mode: {e}")
            
        return "Unknown"
        
    def parse_offload_mode_line(self, line: str) -> Optional[str]:
        """Parse offload mode from a log line"""
        # Focus on PEER encoding mode (server-side) for GPU vs CPU offload
        if "Peer is Hardware-based" in line:
            return "GPU Offload"  # Server using GPU encoding
        elif "Peer is Software-based" in line:
            return "CPU Offload"  # Server using CPU encoding
        # Server-side hardware encoding indicators
        elif "NVENC" in line or ("Hardware" in line and "encoder" in line):
            return "GPU Offload"
        
        # Note: Client-side "Hardware accelerated mode enabled" with METAL
        # refers to Mac's Metal renderer, not server GPU offload mode
        
        return None
    
    def read_new_data(self) -> bool:
        """Read new data from the current log file"""
        if not self.current_log_file or not os.path.exists(self.current_log_file):
            self.current_log_file = self.find_current_log_file()
            self.last_position = 0
            
        if not self.current_log_file:
            return False
            
        try:
            with open(self.current_log_file, 'r') as f:
                # Seek to last position
                f.seek(self.last_position)
                
                # Read new lines
                new_lines = f.readlines()
                self.last_position = f.tell()
                
                # Parse new lines for FPS data and offload mode
                fps_updated = False
                for line in new_lines:
                    # Check for FPS data
                    fps_data = self.parse_fps_line(line)
                    if fps_data:
                        self.latest_stats.update(fps_data)
                        fps_updated = True
                    
                    # Check for offload mode
                    offload_mode = self.parse_offload_mode_line(line)
                    if offload_mode:
                        self.latest_stats['offload_mode'] = offload_mode
                        
                return fps_updated
                        
        except Exception as e:
            print(f"Error reading log file: {e}")
            
        return False
    
    def get_current_fps(self) -> Dict:
        """Get the current FPS statistics"""
        # Initialize offload mode if unknown
        if self.latest_stats['offload_mode'] == 'Unknown':
            self.latest_stats['offload_mode'] = self.detect_initial_offload_mode()
        
        # Try to read new data
        self.read_new_data()
        
        # Return current stats with age information
        current_time = time.time()
        age = None
        if self.latest_stats['last_updated']:
            age = current_time - self.latest_stats['last_updated']
            
        return {
            **self.latest_stats,
            'data_age_seconds': age,
            'is_fresh': age is not None and age < 30  # Fresh if < 30 seconds old
        }
    
    def monitor_fps(self, duration_seconds: int = 60):
        """Monitor FPS for a specified duration and print results"""
        print(f"🔍 Real-time FPS Monitor - Reading PCoIP Client Logs")
        print(f"📁 Log directory: {self.log_dir}")
        
        log_file = self.find_current_log_file()
        if log_file:
            print(f"📄 Current log: {os.path.basename(log_file)}")
        else:
            print("❌ No active log file found")
            return
        
        print(f"⏱️  Monitoring for {duration_seconds} seconds...")
        print("=" * 80)
        
        start_time = time.time()
        last_print_time = 0
        
        while time.time() - start_time < duration_seconds:
            current_stats = self.get_current_fps()
            
            # Print updates every 2 seconds if we have new data
            current_time = time.time()
            if current_time - last_print_time >= 2:
                fps = current_stats['fps']  # Displayed FPS (frame draws)
                received = current_stats['received_frames']
                latency = current_stats['rendering_latency_ms']
                offload_mode = current_stats['offload_mode']
                timestamp = current_stats['timestamp']
                is_fresh = current_stats['is_fresh']
                
                status = "🟢 LIVE" if is_fresh else "🔴 STALE"
                mode_icon = "🎮" if offload_mode == "GPU Offload" else "🖥️" if offload_mode == "CPU Offload" else "❓"
                
                print(f"{status} | Display FPS: {fps:5.1f} | Received: {received:5.1f} | "
                      f"Latency: {latency:4.1f}ms | {mode_icon} {offload_mode} | {timestamp or 'No timestamp'}")
                
                last_print_time = current_time
            
            time.sleep(0.5)  # Check twice per second


def main():
    """Test the real-time FPS reader"""
    fps_reader = RealTimeFPSReader()
    
    # Test current FPS reading
    print("📊 Testing Current FPS Reading:")
    current_stats = fps_reader.get_current_fps()
    
    if current_stats['fps'] > 0:
        print(f"✅ Display FPS (primary): {current_stats['fps']} FPS")
        print(f"✅ Received Frames: {current_stats['received_frames']} FPS") 
        print(f"✅ Frame Draws: {current_stats['frame_draws']} FPS")
        print(f"✅ Latency: {current_stats['rendering_latency_ms']} ms")
        print(f"✅ Offload Mode: {current_stats['offload_mode']}")
        print(f"✅ Timestamp: {current_stats['timestamp']}")
        
        if current_stats['is_fresh']:
            print("🟢 Data is FRESH (< 30 seconds old)")
        else:
            print("🔴 Data is STALE (> 30 seconds old)")
    else:
        print("⚠️ No FPS data found (session may be idle)")
    
    print("\n" + "="*50)
    
    # Start real-time monitoring
    try:
        fps_reader.monitor_fps(30)  # Monitor for 30 seconds
    except KeyboardInterrupt:
        print("\n📊 Monitoring stopped by user")


if __name__ == "__main__":
    main()
