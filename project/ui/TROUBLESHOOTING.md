# UI Troubleshooting Guide

## Common Issues and Solutions

### Issue 1: "Template not found" Error

**Solution:**
- Make sure you're running from the project root: `python ui/app.py`
- Or use: `python -m ui.app`
- Check that `ui/templates/index.html` exists

### Issue 2: "Module not found" Errors

**Solution:**
```bash
# Install Flask
pip install flask

# Or install all requirements
pip install -r requirements.txt
```

### Issue 3: Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Use a different port
python ui/app.py
# Then edit app.py to change port 5000 to 5001
```

Or kill the process using port 5000:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill
```

### Issue 4: UI Loads but Buttons Don't Work

**Check:**
1. Open browser console (F12)
2. Look for JavaScript errors
3. Check Network tab for failed API calls

**Common causes:**
- CORS issues (shouldn't happen on localhost)
- JavaScript errors in console
- API endpoints returning errors

### Issue 5: "Cannot connect to server"

**Solution:**
1. Make sure the server is running
2. Check the URL: http://127.0.0.1:5000 (not localhost)
3. Check firewall settings
4. Try: http://localhost:5000

### Issue 6: Dropdown Not Working

**Check:**
1. Make sure `loadMaliciousTemplate()` function exists in JavaScript
2. Check browser console for errors
3. Verify the dropdown ID is `maliciousTemplate`

### Issue 7: API Calls Failing

**Check:**
1. Open browser DevTools (F12)
2. Go to Network tab
3. Try an action (e.g., Initialize System)
4. Check the API response

**Common errors:**
- 404: Endpoint not found
- 500: Server error (check server console)
- CORS: Shouldn't happen on localhost

## Diagnostic Steps

### Step 1: Run Diagnostic Test
```bash
python ui/test_ui.py
```

This will check:
- All imports work
- Template file exists
- Flask app can be created
- Workflow can be initialized

### Step 2: Test Server Start
```bash
python ui/app.py
```

Look for:
- "Starting server on http://127.0.0.1:5000"
- No error messages
- Server stays running

### Step 3: Test in Browser
1. Open http://127.0.0.1:5000
2. Open DevTools (F12)
3. Check Console tab for errors
4. Check Network tab when clicking buttons

### Step 4: Test API Endpoints
```bash
# Test status endpoint
curl http://127.0.0.1:5000/api/status

# Test init endpoint
curl -X POST http://127.0.0.1:5000/api/init -H "Content-Type: application/json" -d "{\"num_senders\":2,\"num_receivers\":3}"
```

## Quick Fixes

### Fix 1: Reinstall Dependencies
```bash
pip install --upgrade flask
pip install -r requirements.txt
```

### Fix 2: Clear Browser Cache
- Press Ctrl+Shift+Delete
- Clear cached images and files
- Refresh page (Ctrl+F5)

### Fix 3: Check Python Version
```bash
python --version
# Should be 3.8 or higher
```

### Fix 4: Run from Correct Directory
```bash
# Make sure you're in project root
cd D:\project
python ui/app.py
```

## Getting Help

If issues persist:

1. **Run diagnostic:**
   ```bash
   python ui/test_ui.py
   ```

2. **Check server logs:**
   - Look at the terminal where `python ui/app.py` is running
   - Check for error messages

3. **Check browser console:**
   - Press F12
   - Look at Console tab
   - Look at Network tab

4. **Test API directly:**
   ```bash
   python ui/test_dynamic_data.py
   ```

## Expected Behavior

When working correctly:
- ✅ Server starts without errors
- ✅ Browser loads the page
- ✅ "Initialize System" button works
- ✅ Dropdowns populate after initialization
- ✅ "Send Message" works
- ✅ "Moderate Messages" works
- ✅ "Receive Messages" works
- ✅ Status updates automatically

If any of these don't work, check the troubleshooting steps above.


