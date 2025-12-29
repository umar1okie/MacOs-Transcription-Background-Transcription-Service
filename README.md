# EchoMind - macOS Real-Time Audio Transcription Service

A lightweight macOS background service that captures system audio and microphone input and transcribes it in real-time using OpenAI's Whisper API (gpt-4o-mini-transcribe).

## Features

- **Real-time transcription** 
- **Dual audio capture**: System audio (YouTube, Zoom, Spotify, etc.) and microphone
- **Multiple interfaces**:
  - Simple UI with live scrolling transcript
  - HTTP API for programmatic control
  - WebSocket API for streaming transcripts to external applications
- **Background service**: Runs as macOS LaunchAgent 
- **Configurable**: Easy JSON configuration for ports, audio sources, and settings

## Requirements

- macOS 12.0 or later
- Python 3.8+
- OpenAI API key
- BlackHole (or similar virtual audio driver) for system audio capture

## Installation

### Quick Install

```bash
cd echomind
./scripts/install.sh
```

The installation script will:
1. Create configuration directory at `~/.echomind/`
2. Install PortAudio (via Homebrew)
3. Optionally create LaunchAgent for auto-start

### Manual Installation

1. **Install dependencies:**
   ```bash
   brew install portaudio
   ```

2. **Install BlackHole** (for system audio capture):
   ```bash
   brew install blackhole-2ch
   ```

   Or download from: https://existential.audio/blackhole/

3. **Configure BlackHole:**
   - Open "Audio MIDI Setup" (in `/Applications/Utilities/`)
   - Create a "Multi-Output Device":
     - Add your speakers/headphones
     - Add BlackHole 2ch
   - Create an "Aggregate Device":
     - Add BlackHole 2ch
     - Add your microphone (if needed)
   - Set the Multi-Output Device as your system audio output

4. **Create configuration directory:**
   ```bash
   mkdir -p ~/.echomind/logs
   ```

5. **Add your OpenAI API key** to `~/.echomind/config.json` or Add from settings Panel inside Ui app

## Configuration

Configuration file location: `~/.echomind/config.json`

```json
{
  "chunk_duration": 2,           // Audio chunk size in seconds
  "control_port": 8766,           // HTTP API port
  "websocket_port": 8765,         // WebSocket server port
  "openai_api_key": "",           // Your OpenAI API key (required)
  "log_level": "info",            // Logging level (debug, info, warning, error)
  "capture_system_audio": true,   // Enable system audio capture
  "capture_microphone": true,     // Enable microphone capture
}
```

### Configuration Notes

- Config is created with defaults on first install
- Service reads config on every start/restart
- Config file is never overwritten on updates
- Edit config and restart service to apply changes
- Logs rotate at 10MB, keeping last 5 files

## Usage

### Running with UI

```bash
Click the EchoMindLauncher.app
```

This opens a simple window with:
- Live scrolling transcript display
- Start/Stop buttons
- Settings Button 

### Running Headless (API-controlled)

```bash
Click the EchomindService.app
```

Control the service via HTTP API (see API section below).


## API Documentation

### HTTP Control API

Default endpoint: `http://localhost:8766`

#### Start Transcription
```bash
curl -X POST http://localhost:8766/start
```

Response:
```json
{
  "status": "success",
  "message": "Transcription started"
}
```

#### Stop Transcription
```bash
curl -X POST http://localhost:8766/stop
```

#### Restart Service
```bash
curl -X POST http://localhost:8766/restart
```

Reloads configuration and restarts transcription.

#### Get Status
```bash
curl http://localhost:8766/status
```

Response:
```json
{
  "status": "running",
  "Clients": "number_of_clients"
  "control_port": 8766,
  "websocket_port": 8765
}
```


#### Stop Echomind UI/Headless
```bash
pkill -9 -f EchoMindLauncher
pkill -9 -f EchoMindService

```





### WebSocket Data Stream

Default endpoint: `ws://localhost:8765`



#### Example Client (Python)

```python
import asyncio
import websockets
import json

async def receive_transcripts():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        while True:
            message = await websocket.recv()
            data = json.loads(message)
            print(f"[{data['source']}] {data['text']}")

asyncio.run(receive_transcripts())
```

#### Example Client (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8765');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`[${data.source}] ${data.text}`);
};
```

## Background Service (LaunchAgent)

### Install as Background Service

During installation, choose "Yes" when prompted to install as a background service, or manually create:

```bash
# LaunchAgent plist location
~/Library/LaunchAgents/com.echomind.service.plist
```

### Start Service

```bash
launchctl load ~/Library/LaunchAgents/com.echomind.service.plist
```

### Stop Service

```bash
launchctl unload ~/Library/LaunchAgents/com.echomind.service.plist
```

### View Logs

```bash
tail -f ~/.echomind/logs/echomind.log
```

## Testing

### Functional Tests

- [ ] Captures audio from YouTube, Zoom, Spotify, Google Meet
- [ ] Captures microphone input
- [ ] Runs 30+ minutes without crashing
- [ ] HTTP API works (tested with curl/Postman)
- [ ] WebSocket streams data correctly
- [ ] Config changes apply after restart
- [ ] Installation creates proper folder structure

## Troubleshooting

### No system audio captured

**Solution**:
1. Verify BlackHole is installed: `brew list blackhole-2ch`
2. Check Audio MIDI Setup configuration
3. Ensure Multi-Output Device is selected as system output
4. Check logs: `tail -f ~/.echomind/logs/echomind.log`

### Port already in use

**Error**: "Port 8766 is already in use"

**Solution**:
1. Check what's using the port: `lsof -i :8766`
2. Change port in config: `~/.echomind/config.json`
3. Restart service: `curl -X POST http://localhost:8766/restart`

### Microphone not working

**Solution**:
1. Grant microphone permission in System Preferences → Security & Privacy
2. Check microphone is selected as input device
3. Verify `capture_microphone: true` in config

### OpenAI API errors

**Error**: "OpenAI API key not found"

**Solution**:
1. Add API key to `~/.echomind/config.json`
2. Verify key is valid at https://platform.openai.com/api-keys
3. Check API quota/billing

### High latency (>2 seconds)

**Solution**:
1. Reduce `chunk_duration` in config (try 1 second)
2. Check network connection
3. Verify system isn't under heavy load

# For PyAudio issues:
brew install portaudio
pip3 install pyaudio --force-reinstall
```

## Log Locations

- Application logs: `~/.echomind/logs/echomind.log`

Logs automatically rotate at 10MB, keeping the last 5 files.

## Uninstallation

```bash
./scripts/uninstall.sh
```

This will:
1. Stop and remove the LaunchAgent
2. Optionally remove configuration and logs

## Example Use Cases

### External Python Application

```python
import requests
import websockets
import asyncio
import json

# Start transcription
response = requests.post('http://localhost:8766/start')
print(response.json())

# Receive transcripts
async def receive():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as ws:
        async for message in ws:
            data = json.loads(message)
            print(f"[{data['source']}] {data['text']}")

asyncio.run(receive())

# Stop transcription when done
requests.post('http://localhost:8766/stop')
```

### Meeting Transcription

1. Start EchoMind before joining Zoom/Google Meet
2. Join meeting
3. EchoMind captures and transcribes all audio

### Content Creation

1. Play YouTube video or podcast
2. Start transcription
3. Get real-time transcript via WebSocket

## Architecture

```
┌─────────────────┐
│  Audio Sources  │ (System Audio + Microphone)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Audio Capture   │ (PyAudio + BlackHole)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Transcription  │ (OpenAI Whisper API)
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│   UI   │ │WebSocket │
└────────┘ └──────────┘
              │
              ▼
     ┌────────────────┐
     │ External Apps  │
     └────────────────┘
```

## What's NOT Included

This is a focused transcription service. The following features are intentionally excluded:

- AI summaries
- Speaker identification
- Database storage
- Search functionality
- Cloud sync
- Offline mode
- Complex UI features

## Contributing

This is a specification-based implementation. For issues or improvements:
1. Check the specification document
2. Verify against acceptance criteria
3. Test with TED Talk videos for accuracy

## Support

For issues or questions:
- Check Troubleshooting section
- Review logs at `~/.echomind/logs/`
- Verify configuration at `~/.echomind/config.json`

## Credits

Built according to the "macOS Real-Time Audio Transcription Service" specification.

- OpenAI Whisper API for transcription
- BlackHole for virtual audio routing
- PyAudio for audio capture
