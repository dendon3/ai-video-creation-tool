# Professional AI Video Creation Tool

## Overview
This tool provides an efficient Python interface for creating professional vertical videos using the json2video API. It streamlines the workflow from the COMPLETE_VIDEO_WORKFLOW.md guide, focusing on the final video composition step with subtitles, voiceover, and optional background music.

## 🎯 What This Creates
- **Professional vertical videos** (9:16 aspect ratio, 1080x1920)
- **Automatic subtitles** with multiple style options
- **Multi-layered audio** (voiceover + background music)
- **Social media ready** content (TikTok/Instagram/YouTube Shorts)

## Features
- **Simple video creation** with voiceover and automatic subtitles
- **Multi-layered videos** with background music support
- **Multiple subtitle styles** (TikTok, Elegant, Minimal)
- **Automatic audio duration management** to prevent black screens
- **Command-line interface** for easy automation
- **Python API** for programmatic usage

## Usage

### Command Line Interface

#### 1. Simple Video (Video + Voiceover + Subtitles)
```bash
python main.py simple \
  --video "https://example.com/video.mp4" \
  --voiceover "https://example.com/voiceover.mp3" \
  --duration 16 \
  --style elegant \
  --output my_video
```

**Parameters:**
- `--video`: URL of the video file (must be 9:16 aspect ratio)
- `--voiceover`: URL of the voiceover audio file
- `--duration`: Video duration in seconds
- `--audio-duration`: (Optional) Audio duration in seconds (auto-calculated if not provided)
- `--style`: Subtitle style - `tiktok`, `elegant`, or `minimal`
- `--output`: Output project name

#### 2. Video with Background Music
```bash
python main.py with-music \
  --video "https://example.com/video.mp4" \
  --voiceover "https://example.com/voiceover.mp3" \
  --music "https://example.com/music.mp3" \
  --duration 16 \
  --music-volume 0.2 \
  --style tiktok \
  --output my_video_with_music
```

**Additional Parameters:**
- `--music`: URL of the background music file
- `--music-volume`: Volume level for background music (0.0-1.0, default: 0.2)

#### 3. Custom Configuration
For advanced users, you can provide a complete json2video configuration:

```bash
python main.py custom \
  --config my_config.json \
  --output custom_video
```

Example `my_config.json`:
```json
{
  "resolution": "instagram-story",
  "quality": "high",
  "elements": [
    {
      "type": "subtitles",
      "language": "en",
      "model": "whisper",
      "settings": {
        "style": "classic-progressive",
        "font-family": "Oswald",
        "font-size": 140,
        "word-color": "#FFD700",
        "position": "center-center",
        "all-caps": true
      }
    }
  ],
  "scenes": [
    {
      "duration": 16,
      "elements": [
        {
          "type": "video",
          "src": "https://example.com/video.mp4",
          "duration": 16,
          "resize": "cover",
          "position": "center-center"
        },
        {
          "type": "audio",
          "src": "https://example.com/voiceover.mp3",
          "start": 0,
          "duration": 14,
          "volume": 1.0
        }
      ]
    }
  ]
}
```

#### 4. Check Project Status
```bash
python main.py status --id PROJECT_ID
```

### Python API Usage

```python
from main import Json2VideoClient, VideoComposer

# Initialize client
client = Json2VideoClient()
composer = VideoComposer(client)

# Create simple video
result = composer.create_simple_video(
    video_url="https://example.com/video.mp4",
    voiceover_url="https://example.com/voiceover.mp3",
    video_duration=16,
    audio_duration=14,  # Optional, auto-calculated if not provided
    subtitle_style="elegant",
    output_name="my_video"
)

# Download URL will be in result["movie"]
print(f"Video ready at: {result['movie']}")
```

### Multi-Scene Videos

```python
scenes = [
    {
        "video_url": "https://example.com/scene1.mp4",
        "duration": 8,
        "voiceover_url": "https://example.com/voiceover1.mp3",
        "audio_duration": 7
    },
    {
        "video_url": "https://example.com/scene2.mp4",
        "duration": 8,
        "voiceover_url": "https://example.com/voiceover2.mp3",
        "audio_duration": 7,
        "music_url": "https://example.com/music.mp3",
        "music_volume": 0.15
    }
]

result = composer.create_multi_scene_video(
    scenes=scenes,
    subtitle_style="tiktok",
    output_name="multi_scene_video"
)
```

## Subtitle Styles

### TikTok Style
- One word at a time animation
- Bold, high contrast colors
- Center positioned
- ALL CAPS

### Elegant Style (Default)
- Progressive word highlighting
- Golden text with shadows
- Professional appearance
- Center positioned

### Minimal Style
- Clean, simple appearance
- White text with black outline
- Bottom positioned
- Regular case

## Important Notes

### Audio Duration Management
The tool automatically ensures audio doesn't exceed video duration to prevent black screens:
- If not specified, audio duration = video duration - 2 seconds
- Maximum audio duration = 75% of video duration
- Always leaves 1-2 seconds buffer at the end

### Video Requirements
- Videos should be in 9:16 aspect ratio (vertical)
- Use `resolution: "instagram-story"` for 1080x1920 output
- Always use `resize: "cover"` to fill the entire screen

### File URLs
All media files (video, audio) must be accessible via public URLs. You can use services like:
- AWS S3
- Google Cloud Storage
- Dropbox (with direct links)
- Any public file hosting service

## Output

The tool will:
1. Create a video project on json2video
2. Monitor the rendering progress
3. Provide the download URL when complete
4. Save the full result to `{output_name}_result.json`

Example output:
```
📹 Creating video project: my_video
🚀 Starting video rendering...
✅ Project created with ID: abc123xyz
⏳ Waiting for rendering to complete...
Status: rendering - Waiting 5 seconds...
Status: rendering - Waiting 5 seconds...
✅ Video rendered successfully!
📥 Download URL: https://json2video.com/output/abc123xyz.mp4
📄 Result saved to: my_video_result.json
```

## Error Handling

The tool includes comprehensive error handling:
- Validates audio duration against video duration
- Checks API responses
- Provides clear error messages
- Implements timeout protection (5 minutes default)

## Complete Workflow Integration

This tool is designed to work with the complete AI video creation workflow:

1. **Generate videos** using VEO3 Fast (see COMPLETE_VIDEO_WORKFLOW.md)
2. **Create voiceover** using ElevenLabs TTS
3. **Generate music** using Lyria2 (optional)
4. **Compose final video** using this tool (main.py)

### 📹 Step-by-Step Complete Workflow

#### Step 1: Generate Videos with VEO3

**1.1 First Video (Text-to-Video):**
```python
# Using falai_veo3_fast
{
    "aspect_ratio": "9:16",  # CRITICAL: Always use 9:16
    "duration": "8s",
    "generate_audio": false,  # We add custom audio later
    "prompt": "A mystical forest path at golden hour, camera slowly moving forward through ancient trees, shot in vertical format perfect for mobile viewing"
}
```

**1.2 Extract Last Frame for Continuity:**
```bash
# Download the video
wget -O part1_video.mp4 "VIDEO_URL_FROM_VEO3"

# Extract the last frame (frame 191 for 8-second video at 24fps)
ffmpeg -i part1_video.mp4 -vf "select=eq(n\,191)" -frames:v 1 last_frame.png
```

**1.3 Second Video (Image-to-Video for seamless continuation):**
```python
# Using falai_veo3_fast_image_to_video
{
    "duration": "8s",
    "generate_audio": false,
    "image_url": "URL_TO_LAST_FRAME_PNG",
    "prompt": "Continue forward through the forest, revealing a magical clearing with glowing fireflies"
}
```

**1.4 Merge Videos:**
```bash
# Create video list
echo "file 'part1_video.mp4'" > video_list.txt
echo "file 'part2_video.mp4'" >> video_list.txt

# Merge without re-encoding
ffmpeg -f concat -safe 0 -i video_list.txt -c copy merged_video.mp4

# Verify duration
ffprobe -v quiet -show_entries format=duration -of csv=p=0 merged_video.mp4
```

#### Step 2: Generate Audio with ElevenLabs

```python
# Using falai_elevenlabs_tts
{
    "voice": "Aria",  # Options: Aria, Sarah, Roger, Laura, Charlie, etc.
    "speed": 1.1,      # 0.7-1.2 range
    "stability": 0.5,  # MUST be 0.0, 0.5, or 1.0
    "style": 0.4,      # 0.0-1.0 range
    "text": "[whispers] In the heart of the ancient forest... [normal] a secret awaits those brave enough to find it."
}
```

**Emotional Tags Available:**
- `[whispers]`, `[laughs]`, `[sighs]`, `[excited]`
- `[sarcastic]`, `[curious]`, `[crying]`, `[amazed]`

**CRITICAL: Check audio duration:**
```bash
# Audio MUST be shorter than video to avoid black screens
ffprobe -v quiet -show_entries format=duration -of csv=p=0 voiceover.mp3
# For 16-second video, keep audio under 14 seconds
```

#### Step 3: Generate Background Music with Lyria2 (Optional)

```python
# Using falai_lyria2
{
    "prompt": "Atmospheric forest ambiance with soft mystical tones, suitable for voice-over",
    "negative_prompt": "vocals, singing, loud, aggressive, electronic beats",
    "seed": 2105  # Use same seed for consistent style
}
```

#### Step 4: Upload Assets
Upload all files to accessible URLs (S3, Google Cloud Storage, etc.):
- merged_video.mp4
- voiceover.mp3
- background_music.mp3 (if using)

#### Step 5: Compose Final Video with This Tool

```bash
# Simple version (video + voiceover + subtitles)
python main.py simple \
  --video "https://storage.com/merged_video.mp4" \
  --voiceover "https://storage.com/voiceover.mp3" \
  --duration 16 \
  --audio-duration 14 \
  --style elegant \
  --output final_video

# With background music
python main.py with-music \
  --video "https://storage.com/merged_video.mp4" \
  --voiceover "https://storage.com/voiceover.mp3" \
  --music "https://storage.com/background_music.mp3" \
  --duration 16 \
  --audio-duration 14 \
  --music-volume 0.15 \
  --style tiktok \
  --output final_video_with_music
```

### 🎬 Advanced Multi-Part Videos

For longer stories (24+ seconds), create multiple segments:

```bash
# Extract last frame from each video for continuity
for i in 1 2 3; do
  ffmpeg -i part${i}_video.mp4 -vf "select=eq(n\,191)" -frames:v 1 last_frame_${i}.png
done

# Merge all parts
echo "file 'part1_video.mp4'" > video_list.txt
echo "file 'part2_video.mp4'" >> video_list.txt
echo "file 'part3_video.mp4'" >> video_list.txt
ffmpeg -f concat -safe 0 -i video_list.txt -c copy complete_story.mp4
```

### 🔧 Utility Commands

**Check video properties:**
```bash
# Duration
ffprobe -v quiet -show_entries format=duration -of csv=p=0 video.mp4

# Resolution and aspect ratio
ffprobe -v quiet -select_streams v:0 -show_entries stream=width,height -of csv=p=0 video.mp4

# Frame count
ffprobe -v quiet -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 video.mp4
```

**Trim audio if too long:**
```bash
# Trim to specific duration (e.g., 14 seconds)
ffmpeg -i input_audio.mp3 -t 14 -acodec copy trimmed_audio.mp3
```

**Convert video to 9:16 if needed:**
```bash
# Crop to 9:16 aspect ratio
ffmpeg -i input.mp4 -vf "crop=ih*9/16:ih" -c:a copy output_9x16.mp4
```

### Example Complete Workflow

```bash
# Step 1: Generate your video using VEO3 (external process)
# Step 2: Generate voiceover using ElevenLabs (external process)
# Step 3: Optional - Generate background music using Lyria2 (external process)

# Step 4: Compose final video with this tool
python main.py simple \
  --video "https://your-storage.com/generated_video.mp4" \
  --voiceover "https://your-storage.com/elevenlabs_audio.mp3" \
  --duration 16 \
  --style elegant \
  --output final_video

# Your professional video with subtitles is ready!
```

## 📊 Expected Results & Timing

### Rendering Times
- **VEO3 Video Generation:** 60-90 seconds per 8-second video
- **ElevenLabs TTS:** 5-15 seconds
- **Lyria2 Music:** 30-60 seconds
- **json2video Composition:** 30-60 seconds
- **Total Process:** 3-5 minutes for complete 16-second video

### Output Specifications
- **Format:** MP4
- **Resolution:** 1080x1920 (9:16 aspect ratio)
- **File Size:** 10-25MB depending on length
- **Quality:** Professional, watermark-free

## ⚠️ Critical Success Factors

### 1. Audio Duration Management
- **ALWAYS check audio duration before final composition**
- Voice-over must be 1-2 seconds shorter than video
- Use `ffprobe` to verify durations
- Auto-calculation: `audio_duration = video_duration - 2`

### 2. Aspect Ratio Consistency
- VEO3: Always use `"aspect_ratio": "9:16"`
- json2video: Always use `"resolution": "instagram-story"`
- Resize: Always use `"cover"` not `"fit"`

### 3. Video Continuity (Multi-part videos)
- Extract frame 191 for 8-second videos at 24fps
- Maintain consistent lighting and atmosphere
- Use same camera movement direction
- Keep color palette consistent

### 4. Quality Checklist
- [ ] Video fills entire screen (no black bars)
- [ ] Audio ends before video (no black screen)
- [ ] Subtitles clearly visible
- [ ] Voice-over properly timed
- [ ] Background music balanced (0.15-0.25 volume)
- [ ] Resolution exactly 1080x1920

## Troubleshooting

### Black screen at the end
- Reduce audio duration or use auto-calculation
- Ensure audio is at least 1-2 seconds shorter than video

### Subtitles not visible
- Try a different subtitle style
- Check color contrast settings

### API errors
- Verify all URLs are publicly accessible
- Check file formats (MP4 for video, MP3 for audio)
- Ensure API key is valid

## Support

For detailed information about the complete video creation workflow, refer to `COMPLETE_VIDEO_WORKFLOW.md`.

For json2video API documentation, visit: https://json2video.com/docs

## 🚀 Quick Reference

### Required APIs
- **VEO3 Fast** (fal.ai) - Video generation
- **ElevenLabs TTS** (fal.ai) - Voice generation
- **Lyria2** (fal.ai) - Music generation
- **json2video** - Final composition (API Key included in main.py)