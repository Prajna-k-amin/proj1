# Quick Fix for UI Issues

## If UI is Not Working

### Step 1: Check Dependencies
```bash
pip install flask
```

### Step 2: Run Diagnostic
```bash
python ui/test_ui.py
```

### Step 3: Start UI Correctly
```bash
# From project root
cd D:\project
python ui/app.py
```

### Step 4: Open Browser
- Go to: http://127.0.0.1:5000
- If that doesn't work, try: http://localhost:5000

### Step 5: Check Browser Console
- Press F12
- Look for errors in Console tab
- Check Network tab for failed requests

## Common Fixes

### Fix 1: Template Not Found
**Error:** `TemplateNotFound: index.html`

**Solution:**
- Make sure you're in project root: `D:\project`
- Run: `python ui/app.py` (not from ui directory)

### Fix 2: Import Errors
**Error:** `ModuleNotFoundError: No module named 'fbme'`

**Solution:**
```bash
# Install in editable mode
pip install -e .
```

### Fix 3: Port Already in Use
**Error:** `Address already in use`

**Solution:**
- Close other Flask apps
- Or change port in `ui/app.py` (line 274): `port=5001`

### Fix 4: JavaScript Errors
**Check:**
1. Open browser DevTools (F12)
2. Console tab shows errors
3. Fix any JavaScript issues

## Test the UI

1. **Start server:**
   ```bash
   python ui/app.py
   ```

2. **Open browser:** http://127.0.0.1:5000

3. **Test workflow:**
   - Click "Initialize System"
   - Select sender/receiver
   - Type a message
   - Click "Send Encrypted Message"
   - Click "Moderate All Pending"
   - Click "Receive & Decrypt Messages"

## Still Not Working?

Run this diagnostic:
```bash
python ui/test_ui.py
```

This will tell you exactly what's wrong.


