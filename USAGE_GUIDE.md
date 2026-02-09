# Quick Start Guide - After Fixes

## What Was Fixed
✅ **SSL Connection Errors** - Proper SSL configuration now handles secure connections to Tidal's servers  
✅ **Partial Downloads** - Retry logic ensures failed downloads are attempted 3 times  
✅ **Error Visibility** - Clear error messages show why downloads fail  
✅ **Network Resilience** - Timeouts and connection pooling handle temporary issues  

## How to Use

### 1. Start the GUI
```bash
python gui.py
```

### 2. Add Albums to Queue
- Paste a Tidal album URL (e.g., `https://tidal.com/album/123456789`)
- Click "➕ Add to Queue"
- Repeat for multiple albums

### 3. Download
- Click "⬇ Download & Convert" (for MP3 320k)
- OR "⬇ FLAC Only" (to keep original quality)

### 4. Monitor Progress
Watch the output log for:
- ✓ **Success messages** - Songs downloaded successfully
- ⚠ **Retry messages** - "Download attempt X/3 failed" (temporary issues, will retry)
- ✗ **Error messages** - Final failures after all retries (shows the reason)

## What to Expect

### Before Fixes
- 4 out of 14 songs downloaded (silent failures)
- "Cannot connect to host lgf.audio.tidal.com:443 ssl:default"
- No indication which songs failed or why

### After Fixes
- All songs attempted with retries
- Clear error messages for any failures
- SSL connection issues resolved
- Retry attempts visible in logs

## Troubleshooting

### If Songs Still Fail
1. **Check token** - Click "🔑 Need login token? Open Tidal" to refresh
2. **Check network** - Temporary network issues will auto-retry
3. **Check errors** - Read the error message for specific issues:
   - "401" = Token expired, refresh login
   - "403" = No permission, check subscription
   - "404" = Track not found
   - Timeout = Network too slow, will retry

### Token Refresh
If you see authentication errors:
1. Click the "🔑 Need login token?" link in the GUI
2. Log into Tidal in your browser
3. The token will auto-refresh
4. Try downloading again

## Advanced Options

### Retry Configuration
You can adjust retry behavior by editing the downloader:
- `MAX_RETRIES = 3` - Number of retry attempts
- `RETRY_DELAY = 2` - Seconds between retries
- Located in: `tiddl/tiddl/cli/commands/download/downloader.py`

### Timeout Configuration
Adjust timeouts if needed:
- `total=300` - Total request timeout (5 minutes)
- `connect=30` - Connection timeout (30 seconds)
- `sock_read=60` - Read timeout (1 minute)

## Notes
- Downloads now retry automatically on failure
- Each retry waits 2 seconds before attempting again
- SSL connections use system certificates (secure by default)
- Connection pooling reuses connections for better performance
