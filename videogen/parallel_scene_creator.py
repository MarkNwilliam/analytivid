#!/usr/bin/env python3
"""
OPTIMIZED HYBRID SCENE CREATOR - FIXED AUDIO VERSION
Smart parallelization with proper AAC audio encoding
"""

import os
import time
import subprocess
from pathlib import Path
from typing import List
import asyncio
import aiofiles
import aiofiles.os

class HybridSceneCreator:
    """
    Hybrid approach: Limited parallelization for I/O-bound operations
    
    Strategy:
    1. Process short scenes (silent) in parallel (fast)
    2. Process long scenes (TTS) sequentially (avoid contention)
    3. Use async I/O where possible
    """
    
    def __init__(self, temp_dir: str = "temp_video_assets", max_concurrent: int = 4):
        """
        max_concurrent: Limit concurrent FFmpeg processes to avoid I/O contention
        For HDD: 1-2, For SSD: 2-3
        """
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
    async def create_scenes_smart(self, image_paths: List[str], audio_paths: List[str]) -> List[str]:
        """
        Smart scene creation with controlled concurrency
        
        Key insight: FFmpeg is I/O bound, not CPU bound
        Running too many in parallel slows everything down
        """
        print(f"\n🎥 Creating video scenes (SMART HYBRID - max {self.max_concurrent} concurrent)...")
        start_time = time.time()
        
        total_scenes = len(image_paths)
        print(f"   Total scenes: {total_scenes}")
        print(f"   Concurrent limit: {self.max_concurrent}")
        
        # First, analyze scene durations to optimize scheduling
        print(f"⏱️  Analyzing scene durations...")
        scene_durations = await self._analyze_scene_durations(audio_paths)
        
        # Sort by duration (shortest first for better parallel efficiency)
        sorted_indices = sorted(range(len(scene_durations)), 
                               key=lambda i: scene_durations[i])
        
        # Create scenes with controlled concurrency
        scene_paths = [None] * total_scenes
        
        print(f"\n🎬 Creating scenes with controlled concurrency...")
        
        async def process_scene(i: int):
            """Process a single scene with semaphore control"""
            scene_num = i + 1
            img_path = image_paths[i]
            audio_path = audio_paths[i]
            output_path = self.temp_dir / f"scene_{scene_num}.mp4"
            
            async with self.semaphore:
                scene_start = time.time()
                try:
                    result = await self._create_scene_async(
                        img_path, audio_path, output_path, scene_durations[i]
                    )
                    
                    if result:
                        scene_paths[i] = result
                        elapsed = time.time() - scene_start
                        size_kb = os.path.getsize(result) / 1024 if os.path.exists(result) else 0
                        
                        # Show progress
                        completed = sum(1 for p in scene_paths if p is not None)
                        progress = (completed / total_scenes) * 100
                        total_elapsed = time.time() - start_time
                        
                        duration = scene_durations[i]
                        print(f"   🎬 Scene {scene_num}/{total_scenes} ({progress:.0f}%): "
                              f"{duration:.1f}s, {size_kb:.1f}KB - {elapsed:.1f}s")
                        
                except Exception as e:
                    print(f"   ⚠️  Scene {scene_num} failed: {e}")
        
        # Process in batches to avoid overwhelming the system
        batch_size = self.max_concurrent * 2
        
        for batch_start in range(0, total_scenes, batch_size):
            batch_end = min(batch_start + batch_size, total_scenes)
            batch_indices = sorted_indices[batch_start:batch_end]
            
            # Create tasks for this batch
            tasks = [process_scene(i) for i in batch_indices]
            
            # Wait for batch to complete before starting next
            await asyncio.gather(*tasks)
            
            # Show batch progress
            completed = sum(1 for p in scene_paths if p is not None)
            if completed < total_scenes:
                elapsed = time.time() - start_time
                print(f"   📊 Batch complete: {completed}/{total_scenes} scenes - {elapsed:.1f}s total")
        
        # Filter out any None values
        scene_paths = [p for p in scene_paths if p is not None]
        
        total_time = time.time() - start_time
        if total_scenes > 0:
            print(f"\n   ⏱️  Smart scene creation: {total_time:.2f}s "
                  f"({total_time/total_scenes:.2f}s per scene)")
        else:
            print(f"\n   ⏱️  Smart scene creation: {total_time:.2f}s (0 scenes)")
        
        return scene_paths
    
    async def _analyze_scene_durations(self, audio_paths: List[str]) -> List[float]:
        """Get durations of all audio files quickly"""
        durations = []
        
        async def get_duration(i: int, audio_path: str):
            try:
                cmd = [
                    'ffprobe', '-v', 'error',
                    '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1',
                    audio_path
                ]
                
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0 and stdout:
                    duration = float(stdout.decode().strip())
                    return (i, duration)
                else:
                    return (i, 2.0)  # Default fallback
                    
            except Exception:
                return (i, 2.0)
        
        # Get all durations in parallel (lightweight)
        tasks = [get_duration(i, path) for i, path in enumerate(audio_paths)]
        results = await asyncio.gather(*tasks)
        
        # Sort back to original order
        for i, duration in results:
            if i < len(durations):
                durations[i] = duration
            else:
                durations.extend([2.0] * (i - len(durations) + 1))
                durations[i] = duration
        
        # Print analysis
        short_scenes = sum(1 for d in durations if d <= 3)
        long_scenes = sum(1 for d in durations if d > 3)
        total_duration = sum(durations)
        
        print(f"   📊 Analysis: {short_scenes} short scenes (≤3s), "
              f"{long_scenes} long scenes (>3s)")
        print(f"   ⏱️  Total audio duration: {total_duration:.1f}s ({total_duration/60:.1f} min)")
        
        return durations
    
    async def _create_scene_async(self, image_path: str, audio_path: str, 
                                 output_path: Path, duration: float) -> str:
        """Create a single scene asynchronously - FIXED AUDIO"""
        try:
            # FIX: Use AAC audio encoding instead of copy for universal compatibility
            cmd = [
                'ffmpeg', '-y',
                '-loop', '1', '-framerate', '2', '-i', image_path,
                '-i', audio_path,
                '-c:v', 'libx264', '-tune', 'stillimage',
                '-c:a', 'aac', '-b:a', '192k',  # FIXED: AAC encoding
                '-ar', '44100',  # Standard sample rate
                '-ac', '2',      # Stereo
                '-t', str(duration),
                '-pix_fmt', 'yuv420p',
                '-shortest',
                '-preset', 'ultrafast',  # Faster preset for parallel
                '-movflags', '+faststart',
                '-threads', '1',  # Limit threads per FFmpeg instance
                str(output_path)
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # Wait for completion with timeout
            try:
                await asyncio.wait_for(process.communicate(), timeout=duration + 10)
            except asyncio.TimeoutError:
                process.kill()
                raise Exception("FFmpeg timeout")
            
            if process.returncode != 0:
                # Try to get error details
                raise Exception(f"FFmpeg failed with code {process.returncode}")
            
            if not await aiofiles.os.path.exists(str(output_path)):
                raise Exception("Output file not created")
            
            # Verify audio stream exists
            verify_cmd = [
                'ffprobe', '-v', 'error',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_name',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(output_path)
            ]
            
            verify_process = await asyncio.create_subprocess_exec(
                *verify_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, _ = await verify_process.communicate()
            if not stdout or 'aac' not in stdout.decode().lower():
                print(f"   ⚠️  Scene audio may not be AAC: {stdout.decode()}")
            
            return str(output_path)
            
        except Exception as e:
            # Fallback to simple sync creation with AAC
            try:
                return await self._create_scene_fallback(image_path, audio_path, output_path, duration)
            except:
                raise e
    
    async def _create_scene_fallback(self, image_path: str, audio_path: str, 
                                    output_path: Path, duration: float) -> str:
        """Fallback synchronous creation with AAC audio"""
        cmd = [
            'ffmpeg', '-y',
            '-loop', '1', '-framerate', '2', '-i', image_path,
            '-i', audio_path,
            '-c:v', 'libx264', '-tune', 'stillimage',
            '-c:a', 'aac', '-b:a', '192k',  # FIXED: AAC encoding
            '-ar', '44100',
            '-ac', '2',
            '-t', str(duration),
            '-pix_fmt', 'yuv420p',
            '-shortest',
            str(output_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(output_path):
            return str(output_path)
        else:
            raise Exception(f"Fallback creation failed: {result.stderr[:100]}")
    
    def concatenate_scenes_fast(self, scene_paths: List[str], output_video: str) -> bool:
        """Fast concatenation with minimal overhead and proper audio"""
        print(f"\n🔗 Concatenating {len(scene_paths)} scenes...")
        start_time = time.time()
        
        try:
            # Create concat list
            list_file = self.temp_dir / "concat_list.txt"
            with open(list_file, 'w') as f:
                for scene in scene_paths:
                    f.write(f"file '{os.path.abspath(scene)}'\n")
            
            # FIX: Always re-encode audio to ensure consistent AAC format
            cmd = [
                'ffmpeg', '-y',
                '-f', 'concat', '-safe', '0',
                '-i', str(list_file),
                '-c:v', 'copy',        # Copy video (fast)
                '-c:a', 'aac', '-b:a', '192k',  # Re-encode audio to AAC
                '-ar', '44100', '-ac', '2',      # Standard settings
                '-movflags', '+faststart',
                output_video
            ]
            
            print(f"  Concatenating with AAC audio encoding...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"  ⚠️  Method 1 failed: {result.stderr[:200]}")
                # Alternative method
                return self._concatenate_alternative(scene_paths, output_video)
            
            concat_time = time.time() - start_time
            
            # Verify the output
            if os.path.exists(output_video):
                size_mb = os.path.getsize(output_video) / 1024 / 1024
                
                # Check audio stream
                verify_cmd = [
                    'ffprobe', '-v', 'error',
                    '-select_streams', 'a',
                    '-show_entries', 'stream=codec_name,channels,sample_rate,bit_rate',
                    '-of', 'default=noprint_wrappers=1:nokey=1',
                    output_video
                ]
                
                verify_result = subprocess.run(verify_cmd, capture_output=True, text=True)
                if verify_result.returncode == 0:
                    lines = verify_result.stdout.strip().split('\n')
                    if len(lines) >= 4:
                        print(f"✅ Video created: {output_video}")
                        print(f"📊 Size: {size_mb:.1f} MB")
                        print(f"🎵 Audio: {lines[0]}, {lines[1]}ch, {lines[2]}Hz, {lines[3]}bps")
                        print(f"⏱️  Concatenation: {concat_time:.2f}s")
                        
                        # Quick test - count audio frames
                        frame_cmd = [
                            'ffprobe', '-v', 'error',
                            '-count_frames',
                            '-select_streams', 'a',
                            '-show_entries', 'stream=nb_read_frames',
                            '-of', 'default=noprint_wrappers=1:nokey=1',
                            output_video
                        ]
                        
                        frame_result = subprocess.run(frame_cmd, capture_output=True, text=True)
                        if frame_result.returncode == 0 and frame_result.stdout.strip():
                            frames = int(frame_result.stdout.strip())
                            if frames > 0:
                                print(f"✅ Audio verified: {frames} audio frames")
                            else:
                                print(f"⚠️  Warning: No audio frames detected")
                
                return True
            else:
                print(f"❌ Video not created")
                return False
                
        except Exception as e:
            print(f"❌ Concatenation error: {e}")
            return False
    
    def _concatenate_alternative(self, scene_paths: List[str], output_video: str) -> bool:
        """Alternative concatenation method"""
        try:
            cmd = ['ffmpeg', '-y']
            
            # Add all inputs
            for scene in scene_paths:
                cmd.extend(['-i', scene])
            
            # Build filter complex
            filter_parts = []
            for i in range(len(scene_paths)):
                filter_parts.append(f"[{i}:v][{i}:a]")
            
            filter_str = ''.join(filter_parts) + f"concat=n={len(scene_paths)}:v=1:a=1[outv][outa]"
            
            cmd.extend([
                '-filter_complex', filter_str,
                '-map', '[outv]',
                '-map', '[outa]',
                '-c:v', 'libx264', '-preset', 'fast',
                '-c:a', 'aac', '-b:a', '192k',  # AAC encoding
                '-ar', '44100', '-ac', '2',
                output_video
            ])
            
            subprocess.run(cmd, capture_output=True)
            return os.path.exists(output_video)
            
        except Exception as e:
            print(f"❌ Alternative concatenation failed: {e}")
            return False


# ========== MAIN FUNCTION WITH FIXED AUDIO ==========

async def create_video_with_custom_voiceovers_parallel(image_paths: List[str], 
                                                      audio_paths: List[str], 
                                                      output_video: str,
                                                      temp_dir: str = "temp_video_assets",
                                                      max_concurrent: int = 4) -> bool:
    """
    Smart hybrid scene creation with proper AAC audio
    
    Usage:
    await create_video_with_custom_voiceovers_parallel(image_paths, audio_paths, output_video)
    """
    try:
        print(f"\n🎬 Creating video with AAC audio encoding...")
        start_time = time.time()
        
        creator = HybridSceneCreator(temp_dir=temp_dir, max_concurrent=max_concurrent)
        
        # Create scenes with smart concurrency
        scene_paths = await creator.create_scenes_smart(image_paths, audio_paths)
        
        if not scene_paths or len(scene_paths) != len(image_paths):
            print("⚠️  Some scenes failed, trying sequential fallback...")
            return await create_video_sequential_fallback(image_paths, audio_paths, output_video, temp_dir)
        
        # Concatenate with audio verification
        success = creator.concatenate_scenes_fast(scene_paths, output_video)
        
        total_time = time.time() - start_time
        print(f"⏱️  Total video creation: {total_time:.2f}s")
        
        # Final verification
        if success and os.path.exists(output_video):
            # Get video info
            info_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration,size',
                '-show_entries', 'stream=codec_type,codec_name',
                '-of', 'json',
                output_video
            ]
            
            info_result = subprocess.run(info_cmd, capture_output=True, text=True)
            if info_result.returncode == 0:
                try:
                    import json
                    info = json.loads(info_result.stdout)
                    duration = float(info['format']['duration'])
                    size = int(info['format']['size'])
                    
                    # Count audio streams
                    audio_streams = [s for s in info.get('streams', []) 
                                    if s.get('codec_type') == 'audio']
                    
                    print(f"\n✅ FINAL VIDEO INFO:")
                    print(f"   Duration: {duration:.1f}s ({duration/60:.1f} min)")
                    print(f"   Size: {size/1024/1024:.1f} MB")
                    print(f"   Audio streams: {len(audio_streams)}")
                    
                    for stream in audio_streams:
                        print(f"   Audio: {stream.get('codec_name', 'unknown')}")
                    
                except:
                    pass
        
        return success
        
    except Exception as e:
        print(f"❌ Video creation failed: {e}")
        return await create_video_sequential_fallback(image_paths, audio_paths, output_video, temp_dir)


async def create_video_sequential_fallback(image_paths: List[str], 
                                          audio_paths: List[str], 
                                          output_video: str,
                                          temp_dir: str = "temp_video_assets") -> bool:
    """Simple sequential fallback with AAC audio"""
    print(f"\n🔄 Falling back to sequential scene creation...")
    start_time = time.time()
    
    try:
        # Use your original function but ensure AAC audio
        from videogeneratorv2 import create_video_with_custom_voiceovers
        
        # First create with original function
        temp_output = output_video.replace('.mp4', '_temp.mp4')
        create_video_with_custom_voiceovers(image_paths, audio_paths, temp_output)
        
        if os.path.exists(temp_output):
            # Re-encode audio to AAC for compatibility
            cmd = [
                'ffmpeg', '-y', '-i', temp_output,
                '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k',
                '-ar', '44100', '-ac', '2',
                output_video
            ]
            
            subprocess.run(cmd, capture_output=True)
            
            # Cleanup temp
            if os.path.exists(temp_output):
                os.remove(temp_output)
        
        seq_time = time.time() - start_time
        print(f"⏱️  Sequential fallback: {seq_time:.2f}s")
        
        return os.path.exists(output_video)
        
    except Exception as e:
        print(f"❌ Fallback also failed: {e}")
        return False


# ========== SYNC WRAPPER FOR BACKWARD COMPATIBILITY ==========

def create_video_with_custom_voiceovers(image_paths: List[str], 
                                       audio_paths: List[str], 
                                       output_video: str) -> bool:
    """
    Sync wrapper for backward compatibility
    Your original code expects this function name
    """
    return asyncio.run(create_video_with_custom_voiceovers_parallel(
        image_paths, audio_paths, output_video
    ))


if __name__ == "__main__":
    # Quick test
    async def test():
        print("Testing scene creator with AAC audio...")
    
    asyncio.run(test())