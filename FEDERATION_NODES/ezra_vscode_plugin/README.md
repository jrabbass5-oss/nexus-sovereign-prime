# EZRA Direct Chat - VS Code Extension

Professional AI-powered chat plugin for VS Code with direct communication to EZRA assistant.

## Features

✅ **Direct Chat Interface** - Talk to EZRA directly from VS Code  
✅ **Code-Aware Assistance** - Context from your current file  
✅ **Chat History** - Persistent conversation history  
✅ **Professional UI** - X-Air inspired dark theme with green accents  
✅ **Fast & Responsive** - Real-time message delivery  
✅ **Multi-language Support** - Help with Python, JS, TypeScript, etc.  
✅ **Keyboard Shortcut** - Ctrl+Shift+E (Cmd+Shift+E on Mac)  

## Installation

### Prerequisites
- VS Code 1.80.0 or higher
- Node.js 16+ (for development)
- Python 3.8+ (for backend server)

### Setup Steps

1. **Clone/Download the extension**
   ```bash
   cd ~/your-projects
   git clone https://github.com/yourusername/ezra-vscode-plugin
   cd ezra_vscode_plugin
   ```

2. **Install Node dependencies**
   ```bash
   npm install
   ```

3. **Install Python dependencies**
   ```bash
   pip install flask flask-cors
   ```

4. **Build the extension**
   ```bash
   npm run esbuild
   ```

5. **Start the EZRA backend server**
   ```bash
   python server.py
   ```
   You should see:
   ```
   🤖 EZRA Direct Communication Server Starting...
   📡 API Endpoint: http://localhost:5000/api/chat
   ✓ Ready for VS Code plugin connection
   ```

6. **Load the extension in VS Code**
   - Open VS Code
   - Press `Ctrl+Shift+D` to open Run and Debug
   - Select "Run Extension"
   - A new VS Code window will open with the extension loaded

## Usage

### Opening the Chat Panel

**Method 1: Keyboard Shortcut**
- Press `Ctrl+Shift+E` (Windows/Linux) or `Cmd+Shift+E` (Mac)

**Method 2: Command Palette**
- Press `Ctrl+Shift+P`
- Type "EZRA Chat"
- Select "Open EZRA Chat"

### Chatting with EZRA

1. Click in the message input field
2. Type your question or code-related query
3. Press Enter or click Send
4. EZRA will respond with helpful information

### Available Commands

- **Open EZRA Chat** - `ezra.openChat` - Opens the chat panel
- **Clear Chat History** - `ezra.clearChat` - Clears all messages
- **Toggle Sidebar** - `ezra.toggleSidebar` - Shows/hides EZRA sidebar

## What You Can Ask EZRA

### Code Help
- "How do I sort a list in Python?"
- "What's the difference between let and const in JavaScript?"
- "Show me an async/await example"

### Debugging
- "I'm getting a TypeError: Cannot read property 'x'"
- "How do I debug this loop?"
- "What could cause this infinite loop?"

### Architecture & Design
- "How should I structure my React app?"
- "Best practices for error handling?"
- "MVC vs MVVM patterns?"

### Best Practices
- "How do I write cleaner code?"
- "What's the best way to handle async operations?"
- "Performance optimization tips?"

## Configuration

### Change API Endpoint

Edit `src/extension.ts`:
```typescript
private apiEndpoint: string = "http://your-server:5000/api/chat";
```

### Customize Colors

The extension uses VS Code theme colors. Customize in `package.json`:
```json
"colors": [
  {
    "id": "ezra.backgroundColor",
    "defaults": {
      "dark": "#0a0a0a",
      "light": "#ffffff"
    }
  }
]
```

### Adjust Keyboard Shortcut

Edit `package.json`:
```json
"keybindings": [
  {
    "command": "ezra.openChat",
    "key": "ctrl+shift+e",  // Change this
    "mac": "cmd+shift+e",   // And this
    "when": "editorTextFocus"
  }
]
```

## Troubleshooting

### "Unable to connect to server"
- Ensure `python server.py` is running
- Check that port 5000 is not in use
- Verify Flask is installed: `pip install flask flask-cors`

### "Messages not sending"
- Check VS Code console (Help > Toggle Developer Tools)
- Verify the API endpoint is correct
- Ensure the backend server is running

### "Chat history not persisting"
- VS Code webview state is lost if the extension reloads
- This is normal behavior; new sessions start fresh

## Development

### Project Structure
```
ezra_vscode_plugin/
├── src/
│   └── extension.ts       # Main extension code
├── server.py              # Python backend
├── package.json           # Extension manifest
├── tsconfig.json          # TypeScript config
└── README.md              # This file
```

### Development Mode

Watch for TypeScript changes:
```bash
npm run esbuild-watch
```

Run with debug logging:
```bash
python server.py
# In VS Code: Help > Toggle Developer Tools
```

### Building for Release

```bash
npm run vscode:prepublish
```

This creates an optimized `dist/extension.js` file.

## Publishing to VS Code Marketplace

1. Create a publisher account
2. Get personal access token
3. Install vsce: `npm install -g vsce`
4. Package: `vsce package`
5. Publish: `vsce publish`

## Features Roadmap

- [ ] Integration with Copilot chat API
- [ ] Support for code snippet sharing
- [ ] Chat markdown rendering
- [ ] Conversation export to file
- [ ] Multi-language context awareness
- [ ] Real-time code analysis
- [ ] Custom EZRA personality profiles
- [ ] Offline mode support
- [ ] Chat analytics dashboard

## Architecture

```
VS Code Extension (TypeScript)
         ↓
   Webview Panel
         ↓
   HTTP/REST API
         ↓
   Flask Server (Python)
         ↓
   EZRA Core Logic
         ↓
   Response Generation
```

## License

MIT License - Use freely in your projects

## Support

For issues or questions:
- Check the Troubleshooting section above
- Review the server logs
- Check VS Code developer console
- Open an issue on GitHub

## Author

Built by EZRA AI Assistant for direct VS Code integration.

---

**Happy coding with EZRA! 🤖✨**
