# How to Stop and Restart the Server

## Quick Commands

### In Git Bash:

**Stop the server:**
```bash
bash stop_server.sh
```

**Start the server:**
```bash
bash start_server.sh
```

**Restart (stop + start):**
```bash
bash restart_server.sh
```

---

### In Windows CMD:

**Stop the server:**
```cmd
stop_server.bat
```

**Start the server:**
```cmd
start_server.bat
```

---

## Manual Method (If scripts don't work)

### 1. Stop the server:
Press **Ctrl+C** in the terminal where the server is running

### 2. Force kill if needed:
```bash
# In Git Bash
taskkill //F //IM python.exe

# OR find process on port 8000
netstat -ano | grep 8000
# Then kill the PID shown
taskkill //F //PID <PID_NUMBER>
```

### 3. Start fresh:
```bash
bash start_server.sh
```

---

## To See Changes After Code Updates:

1. **Stop** the server (Ctrl+C or `bash stop_server.sh`)
2. **Wait** 2-3 seconds
3. **Start** the server (`bash start_server.sh`)
4. **Refresh** your browser (F5 or Ctrl+F5 for hard refresh)

---

## Files Created:

- `stop_server.sh` - Bash script to stop server
- `start_server.sh` - Bash script to start server  
- `restart_server.sh` - Bash script to restart server
- `stop_server.bat` - Windows batch script to stop server
- `start_server.bat` - Windows batch script to start server

Use whichever works in your terminal!
