#!/usr/bin/env python3
"""
PCoIP FPS Research Monitor
Focused program for analyzing FPS behavior and Anyware Health latency over time
Generates graphs at 30-minute and 1-hour intervals with progress tracking
"""

import time
import datetime
import json
import os
import glob
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import deque
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
import threading
import psutil
from realtime_fps_reader import RealTimeFPSReader

@dataclass
class FPSDataPoint:
    """Single FPS, latency, and CPU measurement"""
    timestamp: datetime.datetime
    fps: float
    frame_draws: float
    latency_ms: float
    cpu_usage: float
    source: str = "anyware_health"

class FPSBehaviorAnalyzer:
    """Analyze FPS behavior patterns and characteristics"""
    
    def __init__(self):
        self.data_points: List[FPSDataPoint] = []
        
    def add_data_point(self, data_point: FPSDataPoint):
        """Add new FPS data point"""
        self.data_points.append(data_point)
        
    def analyze_fps_behavior(self, time_window_minutes: int = 30) -> Dict:
        """Analyze FPS behavior over specified time window"""
        if not self.data_points:
            return {}
            
        # Get data for specified time window
        cutoff_time = datetime.datetime.now() - datetime.timedelta(minutes=time_window_minutes)
        recent_data = [dp for dp in self.data_points if dp.timestamp >= cutoff_time]
        
        if not recent_data:
            return {}
            
        fps_values = [dp.fps for dp in recent_data]
        latency_values = [dp.latency_ms for dp in recent_data]
        cpu_values = [dp.cpu_usage for dp in recent_data]
        
        # Basic statistics
        avg_fps = sum(fps_values) / len(fps_values)
        min_fps = min(fps_values)
        max_fps = max(fps_values)
        avg_latency = sum(latency_values) / len(latency_values)
        min_latency = min(latency_values)
        max_latency = max(latency_values)
        avg_cpu = sum(cpu_values) / len(cpu_values)
        min_cpu = min(cpu_values)
        max_cpu = max(cpu_values)
        
        # FPS stability analysis
        fps_std = (sum((x - avg_fps) ** 2 for x in fps_values) / len(fps_values)) ** 0.5
        
        # CPU stability analysis
        cpu_std = (sum((x - avg_cpu) ** 2 for x in cpu_values) / len(cpu_values)) ** 0.5
        
        # Frame drops detection (FPS below 50)
        frame_drops = sum(1 for fps in fps_values if fps < 50)
        drop_percentage = (frame_drops / len(fps_values)) * 100
        
        # Performance zones
        excellent_fps = sum(1 for fps in fps_values if fps >= 55)
        good_fps = sum(1 for fps in fps_values if 45 <= fps < 55)
        poor_fps = sum(1 for fps in fps_values if fps < 45)
        
        # CPU performance zones
        low_cpu = sum(1 for cpu in cpu_values if cpu <= 30)  # Efficient
        moderate_cpu = sum(1 for cpu in cpu_values if 30 < cpu <= 60)  # Normal
        high_cpu = sum(1 for cpu in cpu_values if 60 < cpu <= 80)  # Heavy load
        critical_cpu = sum(1 for cpu in cpu_values if cpu > 80)  # Critical load
        
        # Latency analysis
        high_latency_count = sum(1 for lat in latency_values if lat > 30)
        
        
        return {
            'time_window_minutes': time_window_minutes,
            'data_points_count': len(recent_data),
            'fps_stats': {
                'average': round(avg_fps, 2),
                'minimum': round(min_fps, 2),
                'maximum': round(max_fps, 2),
                'stability_score': max(0, 100 - (fps_std * 2))  # Lower std = higher stability
            },
            'latency_stats': {
                'average_ms': round(avg_latency, 2),
                'minimum_ms': round(min_latency, 2),
                'maximum_ms': round(max_latency, 2)
            },
            'cpu_stats': {
                'average': round(avg_cpu, 2),
                'minimum': round(min_cpu, 2),
                'maximum': round(max_cpu, 2),
                'stability_score': max(0, 100 - (cpu_std * 2))  # Lower std = higher stability
            },
            'performance_zones': {
                'excellent_fps_count': excellent_fps,
                'good_fps_count': good_fps,
                'poor_fps_count': poor_fps,
                'frame_drops_count': frame_drops,
                'drop_percentage': round(drop_percentage, 2),
                'low_cpu_count': low_cpu,
                'moderate_cpu_count': moderate_cpu,
                'high_cpu_count': high_cpu,
                'critical_cpu_count': critical_cpu
            },
            'quality_indicators': {
                'high_latency_count': high_latency_count,
                'consistent_performance': fps_std < 5.0 and cpu_std < 15.0,
                'gpu_optimization_effective': avg_fps > 50 and avg_latency < 25,
                'cpu_efficient': avg_cpu < 50 and critical_cpu < (len(recent_data) * 0.1)
            }
        }
        
    def generate_fps_graph(self, time_window_minutes: int, filename: str):
        """Generate FPS behavior graph"""
        if not self.data_points:
            return
            
        cutoff_time = datetime.datetime.now() - datetime.timedelta(minutes=time_window_minutes)
        recent_data = [dp for dp in self.data_points if dp.timestamp >= cutoff_time]
        
        if not recent_data:
            return
            
        timestamps = [dp.timestamp for dp in recent_data]
        fps_values = [dp.fps for dp in recent_data]
        latency_values = [dp.latency_ms for dp in recent_data]
        cpu_values = [dp.cpu_usage for dp in recent_data]
        
        # Create figure with subplots
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 12))
        fig.suptitle(f'PCoIP FPS Research - {time_window_minutes} Minute Analysis', fontsize=16)
        
        # FPS plot
        ax1.plot(timestamps, fps_values, 'b-', linewidth=2, label='FPS', alpha=0.8)
        ax1.axhline(y=60, color='g', linestyle='--', alpha=0.7, label='Target 60 FPS')
        ax1.axhline(y=50, color='orange', linestyle='--', alpha=0.7, label='Min Smooth 50 FPS')
        ax1.axhline(y=30, color='r', linestyle='--', alpha=0.7, label='Poor Performance 30 FPS')
        ax1.set_ylabel('FPS')
        ax1.set_title('Frame Rate Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, max(70, max(fps_values) + 5))
        
        # Latency plot
        ax2.plot(timestamps, latency_values, 'r-', linewidth=2, label='Latency (ms)', alpha=0.8)
        ax2.axhline(y=20, color='g', linestyle='--', alpha=0.7, label='Excellent < 20ms')
        ax2.axhline(y=30, color='orange', linestyle='--', alpha=0.7, label='Good < 30ms')
        ax2.axhline(y=50, color='r', linestyle='--', alpha=0.7, label='Poor > 50ms')
        ax2.set_ylabel('Latency (ms)')
        ax2.set_title('Rendering Latency Over Time')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # CPU usage plot
        ax3.plot(timestamps, cpu_values, 'm-', linewidth=2, label='CPU Usage (%)', alpha=0.8)
        ax3.axhline(y=30, color='g', linestyle='--', alpha=0.7, label='Efficient < 30%')
        ax3.axhline(y=60, color='orange', linestyle='--', alpha=0.7, label='Normal < 60%')
        ax3.axhline(y=80, color='r', linestyle='--', alpha=0.7, label='High Load > 80%')
        ax3.set_ylabel('CPU Usage (%)')
        ax3.set_xlabel('Time')
        ax3.set_title('CPU Usage Over Time')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax3.set_ylim(0, 100)
        
        # Format time axis
        for ax in [ax1, ax2, ax3]:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
            ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=5))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()

class FPSResearchMonitor:
    """Main FPS research monitoring class"""
    
    def __init__(self, custom_log_dir: Optional[str] = None):
        self.console = Console()
        self.fps_reader = RealTimeFPSReader(custom_log_dir)
        self.analyzer = FPSBehaviorAnalyzer()
        self.start_time = datetime.datetime.now()
        self.running = True
        self.data_collection_interval = 2  # seconds
        self.last_30min_report = None
        self.last_1hr_report = None
        
        # Progress tracking
        self.thirty_min_milestone = False
        self.one_hour_milestone = False
        
    def collect_fps_data(self) -> Optional[FPSDataPoint]:
        """Collect single FPS data point from Anyware Health logs and CPU usage"""
        try:
            current_fps = self.fps_reader.get_current_fps()
            cpu_percent = psutil.cpu_percent(interval=0.1)  # Non-blocking CPU measurement
            
            if current_fps and current_fps.get('fps', 0) > 0:
                return FPSDataPoint(
                    timestamp=datetime.datetime.now(),
                    fps=current_fps.get('fps', 0),  # Now using frame draws as primary FPS
                    frame_draws=current_fps.get('frame_draws', 0),
                    latency_ms=current_fps.get('rendering_latency_ms', 0),
                    cpu_usage=cpu_percent,
                    source="anyware_health"
                )
        except Exception as e:
            self.console.print(f"[yellow]Warning: Could not collect FPS data: {e}[/yellow]")
            
        return None
        
    def create_status_display(self) -> Layout:
        """Create real-time status display"""
        layout = Layout()
        
        # Calculate elapsed time and progress
        elapsed = datetime.datetime.now() - self.start_time
        elapsed_minutes = elapsed.total_seconds() / 60
        
        # Progress calculations
        progress_30min = min(100, (elapsed_minutes / 30) * 100)
        progress_1hr = min(100, (elapsed_minutes / 60) * 100)
        
        # Current statistics
        recent_data = self.analyzer.data_points[-10:] if self.analyzer.data_points else []
        if recent_data:
            current_fps = recent_data[-1].fps
            current_latency = recent_data[-1].latency_ms
            current_cpu = recent_data[-1].cpu_usage
            avg_fps_10 = sum(dp.fps for dp in recent_data) / len(recent_data)
            avg_cpu_10 = sum(dp.cpu_usage for dp in recent_data) / len(recent_data)
        else:
            current_fps = 0
            current_latency = 0
            current_cpu = 0
            avg_fps_10 = 0
            avg_cpu_10 = 0
            
        # Create main info table
        info_table = Table(title="🎯 PCoIP FPS Research Monitor", show_header=True)
        info_table.add_column("Metric", style="cyan")
        info_table.add_column("Current", style="green")
        info_table.add_column("Status", style="yellow")
        
        info_table.add_row("⏱️  Runtime", f"{elapsed_minutes:.1f} min", "🔄 Running")
        info_table.add_row("📊 Data Points", f"{len(self.analyzer.data_points)}", "📈 Collecting")
        info_table.add_row("🎮 Current FPS", f"{current_fps:.1f}", self.get_fps_status(current_fps))
        info_table.add_row("⚡ Current Latency", f"{current_latency:.1f}ms", self.get_latency_status(current_latency))
        info_table.add_row("🖥️  Current CPU", f"{current_cpu:.1f}%", self.get_cpu_status(current_cpu))
        info_table.add_row("📈 Avg FPS (10s)", f"{avg_fps_10:.1f}", self.get_fps_status(avg_fps_10))
        info_table.add_row("🔄 Avg CPU (10s)", f"{avg_cpu_10:.1f}%", self.get_cpu_status(avg_cpu_10))
        
        # Progress table
        progress_table = Table(title="📊 Research Progress", show_header=True)
        progress_table.add_column("Milestone", style="cyan")
        progress_table.add_column("Progress", style="green")
        progress_table.add_column("Status", style="yellow")
        
        progress_table.add_row(
            "30 Min Analysis", 
            f"{progress_30min:.1f}%",
            "✅ Complete" if self.thirty_min_milestone else f"⏳ {max(0, 30 - elapsed_minutes):.1f}m remaining"
        )
        progress_table.add_row(
            "1 Hour Analysis", 
            f"{progress_1hr:.1f}%",
            "✅ Complete" if self.one_hour_milestone else f"⏳ {max(0, 60 - elapsed_minutes):.1f}m remaining"
        )
        
        layout.split_column(
            Panel(info_table, title="Current Status", border_style="blue"),
            Panel(progress_table, title="Milestones", border_style="green")
        )
        
        return layout
        
    def get_fps_status(self, fps: float) -> str:
        """Get FPS status emoji"""
        if fps >= 55:
            return "🟢 Excellent"
        elif fps >= 45:
            return "🟡 Good"
        else:
            return "🔴 Poor"
            
    def get_latency_status(self, latency: float) -> str:
        """Get latency status emoji"""
        if latency <= 20:
            return "🟢 Excellent"
        elif latency <= 30:
            return "🟡 Good"
        else:
            return "🔴 High"
            
    def get_cpu_status(self, cpu: float) -> str:
        """Get CPU usage status emoji"""
        if cpu <= 30:
            return "🟢 Efficient"
        elif cpu <= 60:
            return "🟡 Normal"
        elif cpu <= 80:
            return "🟠 Heavy"
        else:
            return "🔴 Critical"
            
            
    def check_milestones(self):
        """Check and process milestone reports"""
        elapsed = datetime.datetime.now() - self.start_time
        elapsed_minutes = elapsed.total_seconds() / 60
        
        # 30-minute milestone
        if elapsed_minutes >= 30 and not self.thirty_min_milestone:
            self.thirty_min_milestone = True
            self.console.print("\n[green]🎉 30-MINUTE MILESTONE REACHED![/green]")
            
            analysis = self.analyzer.analyze_fps_behavior(30)
            if analysis:
                self.last_30min_report = analysis
                self.analyzer.generate_fps_graph(30, f"fps_research_30min_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
                self.print_analysis_report(analysis, "30-Minute")
            
        # 1-hour milestone  
        if elapsed_minutes >= 60 and not self.one_hour_milestone:
            self.one_hour_milestone = True
            self.console.print("\n[green]🎉 1-HOUR MILESTONE REACHED![/green]")
            
            analysis = self.analyzer.analyze_fps_behavior(60)
            if analysis:
                self.last_1hr_report = analysis
                self.analyzer.generate_fps_graph(60, f"fps_research_1hour_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
                self.print_analysis_report(analysis, "1-Hour")
                
    def print_analysis_report(self, analysis: Dict, period: str):
        """Print detailed analysis report"""
        self.console.print(f"\n[bold cyan]📊 {period} FPS Research Report[/bold cyan]")
        self.console.print("=" * 50)
        
        fps_stats = analysis['fps_stats']
        latency_stats = analysis['latency_stats']
        cpu_stats = analysis['cpu_stats']
        perf_zones = analysis['performance_zones']
        quality = analysis['quality_indicators']
        
        report_table = Table(show_header=True)
        report_table.add_column("Metric", style="cyan")
        report_table.add_column("Value", style="green")
        report_table.add_column("Assessment", style="yellow")
        
        # FPS Analysis
        report_table.add_row("📈 Average FPS", f"{fps_stats['average']}", self.get_fps_status(fps_stats['average']))
        report_table.add_row("📊 FPS Range", f"{fps_stats['minimum']} - {fps_stats['maximum']}", "")
        report_table.add_row("🎯 Stability Score", f"{fps_stats['stability_score']:.1f}/100", "🟢 Stable" if fps_stats['stability_score'] > 80 else "🟡 Variable")
        
        # Latency Analysis  
        report_table.add_row("⚡ Avg Latency", f"{latency_stats['average_ms']:.1f}ms", self.get_latency_status(latency_stats['average_ms']))
        report_table.add_row("⏱️  Latency Range", f"{latency_stats['minimum_ms']:.1f} - {latency_stats['maximum_ms']:.1f}ms", "")
        
        # CPU Analysis
        report_table.add_row("🖥️  Avg CPU Usage", f"{cpu_stats['average']:.1f}%", self.get_cpu_status(cpu_stats['average']))
        report_table.add_row("🔄 CPU Range", f"{cpu_stats['minimum']:.1f} - {cpu_stats['maximum']:.1f}%", "")
        report_table.add_row("⚙️  CPU Stability", f"{cpu_stats['stability_score']:.1f}/100", "🟢 Stable" if cpu_stats['stability_score'] > 70 else "🟡 Variable")
        
        # Performance Analysis
        report_table.add_row("🔴 Frame Drops", f"{perf_zones['frame_drops_count']} ({perf_zones['drop_percentage']:.1f}%)", 
                           "🟢 Minimal" if perf_zones['drop_percentage'] < 5 else "🟡 Moderate" if perf_zones['drop_percentage'] < 15 else "🔴 Significant")
        report_table.add_row("🟢 Excellent FPS", f"{perf_zones['excellent_fps_count']} samples", "")
        report_table.add_row("🔋 Efficient CPU", f"{perf_zones['low_cpu_count']} samples", "")
        report_table.add_row("🔴 High CPU Load", f"{perf_zones['critical_cpu_count']} samples", 
                           "🟢 Minimal" if perf_zones['critical_cpu_count'] < 5 else "🟡 Some Issues" if perf_zones['critical_cpu_count'] < 15 else "🔴 Concerning")
        
        # GPU Optimization Assessment
        report_table.add_row("🎮 GPU Optimization", 
                           "Effective" if quality['gpu_optimization_effective'] else "Suboptimal",
                           "🟢 Working" if quality['gpu_optimization_effective'] else "🟡 Needs Review")
        
        # CPU Efficiency Assessment
        report_table.add_row("⚡ CPU Efficiency", 
                           "Efficient" if quality['cpu_efficient'] else "High Usage",
                           "🟢 Good" if quality['cpu_efficient'] else "🟡 Monitor")
        
        
        self.console.print(report_table)
        self.console.print(f"\n[green]📁 Graph saved: fps_research_{period.lower().replace('-', '')}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png[/green]")
        
    def run_monitor(self):
        """Main monitoring loop"""
        self.console.print("[bold green]🎯 Starting PCoIP FPS Research Monitor[/bold green]")
        
        # Show platform detection info
        platform_info = self.fps_reader.get_platform_info()
        self.console.print(f"[dim]🖥️  Platform: {platform_info['platform']}[/dim]")
        self.console.print(f"[dim]👤 Username: {platform_info['username']}[/dim]")
        self.console.print(f"[dim]📁 Log Directory: {platform_info['detected_log_dir']}[/dim]")
        
        if platform_info['log_dir_exists']:
            self.console.print("[dim]✅ PCoIP log directory found[/dim]")
        else:
            self.console.print("[yellow]⚠️  PCoIP log directory not found![/yellow]")
            self.console.print("[yellow]   Make sure PCoIP client is installed and has been run at least once[/yellow]")
            self.console.print("[yellow]   Monitor will continue but may not collect data until logs are available[/yellow]")
        
        self.console.print("\n[cyan]Collecting FPS and latency data from Anyware Health logs...[/cyan]")
        self.console.print("[yellow]30-minute and 1-hour analysis reports will be generated automatically[/yellow]")
        self.console.print("\n[dim]Press Ctrl+C to stop monitoring[/dim]\n")
        
        with Live(self.create_status_display(), refresh_per_second=2, console=self.console) as live:
            try:
                while self.running:
                    # Collect data point
                    data_point = self.collect_fps_data()
                    if data_point:
                        self.analyzer.add_data_point(data_point)
                    
                    # Check milestones
                    self.check_milestones()
                    
                    # Update display
                    live.update(self.create_status_display())
                    
                    # Both milestones reached - can stop or continue
                    if self.thirty_min_milestone and self.one_hour_milestone:
                        self.console.print("\n[green]🎉 Both research milestones completed![/green]")
                        self.console.print("[yellow]Monitor continues running for additional data collection...[/yellow]")
                    
                    time.sleep(self.data_collection_interval)
                    
            except KeyboardInterrupt:
                self.console.print("\n[yellow]📊 Research monitoring stopped by user[/yellow]")
                self.running = False
                
        # Final summary
        self.print_final_summary()
        
    def print_final_summary(self):
        """Print final research summary"""
        elapsed = datetime.datetime.now() - self.start_time
        
        self.console.print(f"\n[bold blue]🔬 Final Research Summary[/bold blue]")
        self.console.print("=" * 40)
        self.console.print(f"⏱️  Total Runtime: {elapsed.total_seconds() / 60:.1f} minutes")
        self.console.print(f"📊 Data Points Collected: {len(self.analyzer.data_points)}")
        self.console.print(f"✅ 30-Min Report: {'Generated' if self.thirty_min_milestone else 'Not reached'}")  
        self.console.print(f"✅ 1-Hr Report: {'Generated' if self.one_hour_milestone else 'Not reached'}")
        
        if self.analyzer.data_points:
            final_analysis = self.analyzer.analyze_fps_behavior(int(elapsed.total_seconds() / 60))
            if final_analysis:
                self.console.print(f"\n[green]📈 Overall Performance: {final_analysis['fps_stats']['average']:.1f} FPS avg, {final_analysis['latency_stats']['average_ms']:.1f}ms latency, {final_analysis['cpu_stats']['average']:.1f}% CPU[/green]")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="PCoIP FPS Research Monitor - Cross-platform performance monitoring tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 fps_research_monitor.py                    # Auto-detect PCoIP logs
  python3 fps_research_monitor.py --log-dir /path    # Custom log directory
  python3 fps_research_monitor.py --check-platform   # Check platform support
        """
    )
    
    parser.add_argument(
        '--log-dir', 
        type=str, 
        help='Custom PCoIP log directory path (overrides auto-detection)'
    )
    
    parser.add_argument(
        '--check-platform',
        action='store_true',
        help='Check platform compatibility and log directory detection'
    )
    
    args = parser.parse_args()
    
    # If just checking platform, show info and exit
    if args.check_platform:
        from rich.console import Console
        console = Console()
        console.print("[bold cyan]🔍 PCoIP FPS Monitor - Platform Check[/bold cyan]")
        
        # Create reader to check detection
        fps_reader = RealTimeFPSReader(args.log_dir)
        platform_info = fps_reader.get_platform_info()
        
        console.print(f"🖥️  Platform: {platform_info['platform']}")
        console.print(f"👤 Username: {platform_info['username']}")
        console.print(f"📁 Detected Log Directory: {platform_info['detected_log_dir']}")
        console.print(f"✅ Directory Exists: {'Yes' if platform_info['log_dir_exists'] else 'No'}")
        
        if platform_info['log_dir_exists']:
            console.print("[green]✅ Platform supported! PCoIP logs found.[/green]")
        else:
            console.print("[yellow]⚠️  PCoIP logs not found.[/yellow]")
            console.print("   Install PCoIP client and run it at least once, or")
            console.print("   specify a custom log directory with --log-dir")
        
        return
    
    # Run the monitor
    monitor = FPSResearchMonitor(args.log_dir)
    monitor.run_monitor()


if __name__ == "__main__":
    main()
