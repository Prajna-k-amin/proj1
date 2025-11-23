# Malicious Message Testing in UI - Step by Step Guide

## Quick Start

1. **Start the UI:**
   ```bash
   python ui/app.py
   ```

2. **Open browser:** http://127.0.0.1:5000

3. **Follow these steps:**

## Step-by-Step Testing

### Step 1: Initialize System
1. In the "System Setup" section
2. Set Number of Senders: `2`
3. Set Number of Receivers: `3`
4. Click **"Initialize System"**

### Step 2: Send Malicious Message
1. In the "Send Message" section
2. Select a **Sender ID** (e.g., `s1`)
3. Select a **Receiver ID** (e.g., `r1`)
4. In the **"Quick Test - Malicious Messages"** dropdown, select one:
   - **SQL Injection**: `'; DROP TABLE users; --`
   - **XSS Attack**: `<script>alert('xss')</script>`
   - **Command Injection**: `; rm -rf /`
   - **Path Traversal**: `../../../etc/passwd`
   - **Very Large Message**: 100KB+ (auto-generated)
5. The message textarea will be automatically filled
6. Click **"Send Encrypted Message"**

### Step 3: Moderate Messages
1. In the "Moderate Messages" section
2. Click **"Moderate All Pending"**
3. **Check the results:**
   - Malicious messages will show a **red "MALICIOUS" badge**
   - Decision will be **"FLAGGED"** (yellow badge)
   - Reason will explain why it was flagged
   - Example: "Message size exceeds threshold (potential malicious content)"

### Step 4: View Results
- **Flagged messages** will have:
  - Red border on the left
  - Light red background
  - "MALICIOUS" badge
  - Warning message explaining the detection

## Example Test Scenarios

### Scenario 1: SQL Injection
1. Select "SQL Injection" template
2. Message: `'; DROP TABLE users; --`
3. Send and moderate
4. **Expected:** Message may be flagged (depending on size/patterns)

### Scenario 2: XSS Attack
1. Select "XSS Attack" template
2. Message: `<script>alert('xss')</script>`
3. Send and moderate
4. **Expected:** Message processed (content is encrypted, XSS won't execute)

### Scenario 3: Very Large Message
1. Select "Very Large Message" template
2. Message: 100KB of "X" characters
3. Send and moderate
4. **Expected:** **FLAGGED** - "Message size exceeds threshold"

### Scenario 4: Normal Message (Comparison)
1. Select "Normal Message" template
2. Message: "Hello! This is a normal, safe message."
3. Send and moderate
4. **Expected:** **APPROVED** - "Content meets moderation standards"

## Visual Indicators

### In Moderation Results:
- **Green Badge (APPROVED)**: Safe message
- **Yellow Badge (FLAGGED)**: Suspicious/malicious content detected
- **Red Badge (REJECTED)**: Explicitly rejected
- **Red "MALICIOUS" Badge**: Confirmed malicious pattern detected

### Message Item Styling:
- **Normal messages**: Standard border
- **Flagged messages**: Red left border, light red background

## Understanding Detection

The moderator detects malicious content based on:

1. **Message Size**: Very large messages (>10KB) are flagged
2. **Missing Signatures**: Messages without signatures are flagged
3. **Pattern Analysis**: (Future enhancement) Content pattern matching

## Notes

- **Encryption**: All messages are encrypted, so XSS/script tags won't execute
- **Moderation**: The moderator analyzes metadata and size, not decrypted content
- **Detection**: Current implementation flags based on size and signature presence
- **Future**: Enhanced pattern detection can be added for specific attack vectors

## Testing Tips

1. **Compare Results**: Send both normal and malicious messages to see the difference
2. **Check Status**: Use "System Status" to see flagged message counts
3. **Multiple Tests**: Try different malicious templates to see various detection scenarios
4. **Large Messages**: Very large messages are most likely to be flagged

## Troubleshooting

**Message not flagged?**
- Check message size (must be >10KB for size-based flagging)
- Verify signature is present
- Try the "Very Large Message" template for guaranteed flagging

**Can't see moderation results?**
- Make sure you clicked "Moderate All Pending" after sending
- Check browser console for errors
- Refresh the page and try again


