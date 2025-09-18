#!/usr/bin/env python3
"""
Professional AI Video Creation Tool
Efficient interaction with json2video API for creating professional vertical videos
"""

import json
import requests
import time
import sys
import argparse
import os
from typing import Dict, Any, Optional, List
from pathlib import Path

# Configuration
API_KEY = os.getenv("JSON2VIDEO_API_KEY")
if not API_KEY:
    print("❌ Error: JSON2VIDEO_API_KEY environment variable is required.")
    print("Please set it using: export JSON2VIDEO_API_KEY='your_api_key_here'")
    sys.exit(1)
else:
    print("✅ Using JSON2VIDEO_API_KEY from environment variable")

API_BASE_URL = "https://api.json2video.com/v2"

# Predefined subtitle styles
SUBTITLE_STYLES = {
    "tiktok": {
        "style": "classic-one-word",
        "max-words-per-line": 1,
        "font-family": "Oswald Bold",
        "font-size": 115,
        "word-color": "#00FF88",
        "line-color": "#FFFFFF",
        "outline-width": 3,
        "outline-color": "#000000",
        "position": "center-center",
        "all-caps": True
    },
    "elegant": {
        "style": "classic-progressive",
        "font-family": "Oswald",
        "font-size": 140,
        "word-color": "#FFD700",
        "shadow-color": "#260B1B",
        "line-color": "#F1E7F4",
        "shadow-offset": 2,
        "box-color": "#260B1B",
        "position": "center-center",
        "all-caps": True
    },
    "minimal": {
        "style": "classic",
        "font-family": "Inter",
        "font-size": 100,
        "word-color": "#FFFFFF",
        "line-color": "#FFFFFF",
        "outline-width": 2,
        "outline-color": "#000000",
        "position": "bottom-center",
        "all-caps": False
    }
}

class Json2VideoClient:
    """Client for interacting with json2video API"""
    
    def __init__(self, api_key: str = API_KEY, base_url: str = API_BASE_URL):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "x-api-key": api_key,  # Back to lowercase as per docs
            "Content-Type": "application/json"
        }
    
    def create_project(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new video project"""
        url = f"{self.base_url}/movies"
        response = requests.post(url, headers=self.headers, json=config)
        response.raise_for_status()
        result = response.json()
        return result
    
    def get_project_status(self, project_id: str) -> Dict[str, Any]:
        """Check the status of a video project"""
        url = f"{self.base_url}/movies"  # GET /v2/movies with project query parameter
        params = {"project": project_id}
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()
    
    def wait_for_completion(self, project_id: str, max_wait: int = 120, check_interval: int = 3) -> Dict[str, Any]:
        """Wait for a project to complete rendering"""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                response = self.get_project_status(project_id)
                movie_data = response.get("movie", {})
                status = movie_data.get("status", "unknown")
                
                if status == "done":
                    print(f"Status: {status} - Complete!")
                    return response
                elif status == "error" or (status == "failed"):
                    message = movie_data.get("message", "Unknown error")
                    raise Exception(f"Project failed: {message}")
                
                elapsed = int(time.time() - start_time)
                print(f"Waiting... [{elapsed}s] Status: {status} ({movie_data.get('message', 'processing')})")
                
                # Flush output to ensure it's displayed immediately
                sys.stdout.flush()
                
                time.sleep(check_interval)
                
            except Exception as e:
                if "Project failed:" in str(e):
                    raise e
                elapsed = int(time.time() - start_time)
                print(f"Waiting... [{elapsed}s] Retrying status check...")
                sys.stdout.flush()
                time.sleep(check_interval)
        
        # Final check before timeout
        try:
            response = self.get_project_status(project_id)
            movie_data = response.get("movie", {})
            if movie_data.get("status") == "done":
                print("Status: done - Complete!")
                return response
        except:
            pass
            
        raise TimeoutError(f"Project did not complete within {max_wait} seconds. Check status manually with: python main.py status --id {project_id}")

class VideoComposer:
    """Compose videos with subtitles and audio"""
    
    def __init__(self, client: Json2VideoClient):
        self.client = client
    
    def create_simple_video(
        self,
        video_url: str,
        voiceover_url: str,
        video_duration: float,
        audio_duration: Optional[float] = None,
        subtitle_style: str = "elegant",
        output_name: str = "output"
    ) -> Dict[str, Any]:
        """
        Create a simple video with voiceover and subtitles
        
        Args:
            video_url: URL of the video file
            voiceover_url: URL of the voiceover audio file
            video_duration: Duration of the video in seconds
            audio_duration: Duration of the audio (if None, uses video_duration - 2)
            subtitle_style: Predefined subtitle style ('tiktok', 'elegant', 'minimal')
            output_name: Name for the output project
        """
        
        # Ensure audio doesn't exceed video duration
        if audio_duration is None:
            audio_duration = min(video_duration - 2, video_duration * 0.75)
        else:
            audio_duration = min(audio_duration, video_duration - 1)
        
        # Get subtitle settings
        subtitle_settings = SUBTITLE_STYLES.get(subtitle_style, SUBTITLE_STYLES["elegant"])
        
        config = {
            "resolution": "instagram-story",
            "quality": "high",
            "elements": [
                {
                    "type": "subtitles",
                    "language": "en",
                    "model": "whisper",
                    "settings": subtitle_settings
                }
            ],
            "scenes": [
                {
                    "duration": video_duration,
                    "elements": [
                        {
                            "type": "video",
                            "src": video_url,
                            "duration": video_duration,
                            "resize": "cover",
                            "position": "center-center"
                        },
                        {
                            "type": "audio",
                            "src": voiceover_url,
                            "start": 0,
                            "duration": audio_duration,
                            "volume": 1.0
                        }
                    ]
                }
            ]
        }
        
        return self._render_video(config, output_name)
    
    def create_video_with_music(
        self,
        video_url: str,
        voiceover_url: str,
        music_url: str,
        video_duration: float,
        audio_duration: Optional[float] = None,
        music_volume: float = 0.2,
        subtitle_style: str = "elegant",
        output_name: str = "output"
    ) -> Dict[str, Any]:
        """
        Create a video with voiceover, background music, and subtitles
        
        Args:
            video_url: URL of the video file
            voiceover_url: URL of the voiceover audio file
            music_url: URL of the background music file
            video_duration: Duration of the video in seconds
            audio_duration: Duration of the voiceover
            music_volume: Volume level for background music (0.0 - 1.0)
            subtitle_style: Predefined subtitle style
            output_name: Name for the output project
        """
        
        # Ensure audio doesn't exceed video duration
        if audio_duration is None:
            audio_duration = min(video_duration - 2, video_duration * 0.75)
        else:
            audio_duration = min(audio_duration, video_duration - 1)
        
        # Get subtitle settings
        subtitle_settings = SUBTITLE_STYLES.get(subtitle_style, SUBTITLE_STYLES["elegant"])
        
        config = {
            "resolution": "instagram-story",
            "quality": "high",
            "elements": [
                {
                    "type": "subtitles",
                    "language": "en",
                    "model": "whisper",
                    "settings": subtitle_settings
                }
            ],
            "scenes": [
                {
                    "duration": video_duration,
                    "elements": [
                        {
                            "type": "video",
                            "src": video_url,
                            "duration": video_duration,
                            "resize": "cover",
                            "position": "center-center"
                        },
                        {
                            "type": "audio",
                            "src": voiceover_url,
                            "start": 0,
                            "duration": audio_duration,
                            "volume": 1.0
                        },
                        {
                            "type": "audio",
                            "src": music_url,
                            "start": 0,
                            "duration": video_duration,
                            "volume": music_volume,
                            "fade-in": 1,
                            "fade-out": 2
                        }
                    ]
                }
            ]
        }
        
        return self._render_video(config, output_name)
    
    def create_multi_scene_video(
        self,
        scenes: List[Dict[str, Any]],
        subtitle_style: str = "elegant",
        output_name: str = "output"
    ) -> Dict[str, Any]:
        """
        Create a video with multiple scenes
        
        Args:
            scenes: List of scene configurations
            subtitle_style: Predefined subtitle style
            output_name: Name for the output project
        
        Scene format:
        {
            "video_url": str,
            "duration": float,
            "voiceover_url": str (optional),
            "audio_duration": float (optional),
            "music_url": str (optional),
            "music_volume": float (optional)
        }
        """
        
        # Get subtitle settings
        subtitle_settings = SUBTITLE_STYLES.get(subtitle_style, SUBTITLE_STYLES["elegant"])
        
        config_scenes = []
        
        for scene in scenes:
            elements = [
                {
                    "type": "video",
                    "src": scene["video_url"],
                    "duration": scene["duration"],
                    "resize": "cover",
                    "position": "center-center"
                }
            ]
            
            # Add voiceover if provided
            if "voiceover_url" in scene:
                audio_duration = scene.get("audio_duration", scene["duration"] - 1)
                audio_duration = min(audio_duration, scene["duration"] - 1)
                
                elements.append({
                    "type": "audio",
                    "src": scene["voiceover_url"],
                    "start": 0,
                    "duration": audio_duration,
                    "volume": 1.0
                })
            
            # Add background music if provided
            if "music_url" in scene:
                elements.append({
                    "type": "audio",
                    "src": scene["music_url"],
                    "start": 0,
                    "duration": scene["duration"],
                    "volume": scene.get("music_volume", 0.2),
                    "fade-in": 1,
                    "fade-out": 2
                })
            
            config_scenes.append({
                "duration": scene["duration"],
                "elements": elements
            })
        
        config = {
            "resolution": "instagram-story",
            "quality": "high",
            "elements": [
                {
                    "type": "subtitles",
                    "language": "en",
                    "model": "whisper",
                    "settings": subtitle_settings
                }
            ],
            "scenes": config_scenes
        }
        
        return self._render_video(config, output_name)
    
    def create_custom_video(self, config: Dict[str, Any], output_name: str = "output") -> Dict[str, Any]:
        """
        Create a video with custom configuration
        
        Args:
            config: Complete json2video configuration
            output_name: Name for the output project
        """
        return self._render_video(config, output_name)
    
    def _render_video(self, config: Dict[str, Any], output_name: str) -> Dict[str, Any]:
        """Render a video and wait for completion"""
        print(f"\n📹 Creating video project: {output_name}")
        print("Configuration:")
        print(json.dumps(config, indent=2))
        
        # Create project
        print("\n🚀 Starting video rendering...")
        project = self.client.create_project(config)
        project_id = project.get("project") or project.get("id")  # Handle both response formats
        
        print(f"✅ Project created with ID: {project_id}")
        
        # Wait for completion
        print("\n⏳ Waiting for rendering to complete...")
        result = self.client.wait_for_completion(project_id)
        
        print(f"\n✅ Video rendered successfully!")
        movie_data = result.get("movie", {})
        download_url = movie_data.get("url")
        if download_url:
            print(f"📥 Download URL: {download_url}")
        else:
            print("📥 Video is ready but download URL not available in response")
        
        return result

def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(description="Professional AI Video Creation Tool")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Simple video command
    simple_parser = subparsers.add_parser("simple", help="Create simple video with voiceover")
    simple_parser.add_argument("--video", required=True, help="URL of the video file")
    simple_parser.add_argument("--voiceover", required=True, help="URL of the voiceover audio")
    simple_parser.add_argument("--duration", type=float, required=True, help="Video duration in seconds")
    simple_parser.add_argument("--audio-duration", type=float, help="Audio duration (auto-calculated if not provided)")
    simple_parser.add_argument("--style", choices=["tiktok", "elegant", "minimal"], default="elegant", help="Subtitle style")
    simple_parser.add_argument("--output", default="output", help="Output project name")
    
    # Video with music command
    music_parser = subparsers.add_parser("with-music", help="Create video with voiceover and background music")
    music_parser.add_argument("--video", required=True, help="URL of the video file")
    music_parser.add_argument("--voiceover", required=True, help="URL of the voiceover audio")
    music_parser.add_argument("--music", required=True, help="URL of the background music")
    music_parser.add_argument("--duration", type=float, required=True, help="Video duration in seconds")
    music_parser.add_argument("--audio-duration", type=float, help="Audio duration")
    music_parser.add_argument("--music-volume", type=float, default=0.2, help="Background music volume (0.0-1.0)")
    music_parser.add_argument("--style", choices=["tiktok", "elegant", "minimal"], default="elegant", help="Subtitle style")
    music_parser.add_argument("--output", default="output", help="Output project name")
    
    # Custom config command
    custom_parser = subparsers.add_parser("custom", help="Create video with custom JSON config")
    custom_parser.add_argument("--config", required=True, help="Path to JSON config file")
    custom_parser.add_argument("--output", default="output", help="Output project name")
    
    # Check status command
    status_parser = subparsers.add_parser("status", help="Check project status")
    status_parser.add_argument("--id", required=True, help="Project ID")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize client and composer
    client = Json2VideoClient()
    composer = VideoComposer(client)
    
    try:
        if args.command == "simple":
            result = composer.create_simple_video(
                video_url=args.video,
                voiceover_url=args.voiceover,
                video_duration=args.duration,
                audio_duration=args.audio_duration,
                subtitle_style=args.style,
                output_name=args.output
            )
            
        elif args.command == "with-music":
            result = composer.create_video_with_music(
                video_url=args.video,
                voiceover_url=args.voiceover,
                music_url=args.music,
                video_duration=args.duration,
                audio_duration=args.audio_duration,
                music_volume=args.music_volume,
                subtitle_style=args.style,
                output_name=args.output
            )
            
        elif args.command == "custom":
            with open(args.config, 'r') as f:
                config = json.load(f)
            result = composer.create_custom_video(config, args.output)
            
        elif args.command == "status":
            status = client.get_project_status(args.id)
            print(json.dumps(status, indent=2))
            return
        
        # Save result to file
        output_file = f"{args.output}_result.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n📄 Result saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()