import * as vscode from "vscode";
import * as path from "path";
import axios from "axios";

export function activate(context: vscode.ExtensionContext) {
  const ezraChat = new EZRAChat(context);

  // Register commands
  context.subscriptions.push(
    vscode.commands.registerCommand("ezra.openChat", () => {
      ezraChat.showChatPanel();
    }),

    vscode.commands.registerCommand("ezra.clearChat", () => {
      ezraChat.clearHistory();
    }),

    vscode.commands.registerCommand("ezra.toggleSidebar", () => {
      vscode.commands.executeCommand("workbench.view.explorer");
    })
  );

  // Register webview panel
  if (vscode.window.registerWebviewPanelSerializer) {
    vscode.window.registerWebviewPanelSerializer("ezra-chat-panel", {
      async deserializeWebviewPanel(
        webviewPanel: vscode.WebviewPanel,
        state: any
      ) {
        ezraChat.revivePanel(webviewPanel, state);
      },
    });
  }
}

class EZRAChat {
  private panel: vscode.WebviewPanel | undefined;
  private context: vscode.ExtensionContext;
  private chatHistory: Array<{ role: "user" | "ezra"; content: string }> = [];
  private apiEndpoint: string = "http://localhost:5000/api/chat"; // Change to your API

  constructor(context: vscode.ExtensionContext) {
    this.context = context;
  }

  showChatPanel(): void {
    if (this.panel) {
      this.panel.reveal(vscode.ViewColumn.Beside);
      return;
    }

    this.panel = vscode.window.createWebviewPanel(
      "ezra-chat-panel",
      "EZRA Chat",
      vscode.ViewColumn.Beside,
      {
        enableScripts: true,
        localResourceRoots: [this.context.extensionUri],
        retainContextWhenHidden: true,
      }
    );

    this.panel.webview.html = this.getWebviewContent();

    // Handle messages from webview
    this.panel.webview.onDidReceiveMessage(
      (message) => this.handleMessage(message),
      undefined,
      this.context.subscriptions
    );

    this.panel.onDidDispose(() => {
      this.panel = undefined;
    });
  }

  private getWebviewContent(): string {
    return `
      <!DOCTYPE html>
      <html lang="en">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>EZRA Chat</title>
        <style>
          * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
          }

          body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #0a0a0a;
            color: #ffffff;
            display: flex;
            flex-direction: column;
            height: 100vh;
            overflow: hidden;
          }

          .header {
            background: #1a1a1a;
            border-bottom: 1px solid #00ff00;
            padding: 15px 20px;
            flex-shrink: 0;
          }

          .header h1 {
            color: #00ff00;
            font-size: 18px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 10px;
          }

          .header-badge {
            display: inline-block;
            background: #00ff00;
            color: #0a0a0a;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
          }

          .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
          }

          .message {
            display: flex;
            gap: 10px;
            animation: slideIn 0.3s ease-out;
          }

          @keyframes slideIn {
            from {
              opacity: 0;
              transform: translateY(10px);
            }
            to {
              opacity: 1;
              transform: translateY(0);
            }
          }

          .message.user {
            justify-content: flex-end;
          }

          .message.ezra {
            justify-content: flex-start;
          }

          .message-avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            flex-shrink: 0;
          }

          .message.user .message-avatar {
            background: #0088ff;
            color: white;
          }

          .message.ezra .message-avatar {
            background: #00ff00;
            color: #0a0a0a;
          }

          .message-bubble {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 8px;
            word-wrap: break-word;
            line-height: 1.4;
          }

          .message.user .message-bubble {
            background: #0088ff;
            color: white;
          }

          .message.ezra .message-bubble {
            background: #1a1a1a;
            border: 1px solid #00ff00;
            color: #ffffff;
          }

          .input-container {
            background: #1a1a1a;
            border-top: 1px solid #00ff00;
            padding: 15px;
            display: flex;
            gap: 10px;
            flex-shrink: 0;
          }

          input {
            flex: 1;
            background: #0a0a0a;
            border: 1px solid #00ff00;
            color: #00ff00;
            padding: 10px 12px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
          }

          input:focus {
            outline: none;
            border-color: #00ff00;
            box-shadow: 0 0 10px rgba(0, 255, 0, 0.3);
          }

          button {
            background: #00ff00;
            color: #0a0a0a;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.2s;
          }

          button:hover {
            background: #00ff00;
            box-shadow: 0 0 10px rgba(0, 255, 0, 0.5);
          }

          button:active {
            transform: scale(0.95);
          }

          .loading {
            display: flex;
            gap: 6px;
            padding: 12px 16px;
          }

          .loading-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #00ff00;
            animation: bounce 1.4s infinite;
          }

          .loading-dot:nth-child(2) {
            animation-delay: 0.2s;
          }

          .loading-dot:nth-child(3) {
            animation-delay: 0.4s;
          }

          @keyframes bounce {
            0%, 80%, 100% {
              opacity: 0.3;
              transform: scale(0.8);
            }
            40% {
              opacity: 1;
              transform: scale(1);
            }
          }

          .empty-state {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            color: #666;
          }

          .empty-state h2 {
            color: #00ff00;
            margin-bottom: 10px;
            font-size: 24px;
          }

          .timestamp {
            font-size: 11px;
            color: #666;
            margin-top: 4px;
          }
        </style>
      </head>
      <body>
        <div class="header">
          <h1>
            <span>🤖 EZRA</span>
            <span class="header-badge">DIRECT</span>
          </h1>
        </div>

        <div class="chat-container" id="chatContainer">
          <div class="empty-state">
            <div>
              <h2>Welcome to EZRA Chat</h2>
              <p>Ask me anything about your project</p>
            </div>
          </div>
        </div>

        <div class="input-container">
          <input
            type="text"
            id="messageInput"
            placeholder="Ask EZRA anything..."
            autocomplete="off"
          />
          <button id="sendBtn">Send</button>
        </div>

        <script>
          const vscode = acquireVsCodeApi();
          const chatContainer = document.getElementById('chatContainer');
          const messageInput = document.getElementById('messageInput');
          const sendBtn = document.getElementById('sendBtn');
          let isLoading = false;

          // Load saved state
          const state = vscode.getState() || { messages: [] };

          function addMessage(role, content) {
            const messageEl = document.createElement('div');
            messageEl.className = \`message \${role}\`;

            const avatar = document.createElement('div');
            avatar.className = 'message-avatar';
            avatar.textContent = role === 'user' ? 'YOU' : 'E';

            const bubble = document.createElement('div');
            bubble.className = 'message-bubble';
            bubble.textContent = content;

            const timestamp = document.createElement('div');
            timestamp.className = 'timestamp';
            timestamp.textContent = new Date().toLocaleTimeString();

            messageEl.appendChild(avatar);
            const bubbleContainer = document.createElement('div');
            bubbleContainer.style.flex = '1';
            bubbleContainer.appendChild(bubble);
            bubbleContainer.appendChild(timestamp);
            messageEl.appendChild(bubbleContainer);

            if (chatContainer.querySelector('.empty-state')) {
              chatContainer.innerHTML = '';
            }

            chatContainer.appendChild(messageEl);
            chatContainer.scrollTop = chatContainer.scrollHeight;

            state.messages.push({ role, content });
            vscode.setState(state);
          }

          function showLoading() {
            const loadingEl = document.createElement('div');
            loadingEl.className = 'message ezra';
            loadingEl.id = 'loadingMessage';
            loadingEl.innerHTML = \`
              <div class="message-avatar">E</div>
              <div class="loading">
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
              </div>
            \`;
            chatContainer.appendChild(loadingEl);
            chatContainer.scrollTop = chatContainer.scrollHeight;
          }

          function hideLoading() {
            const loadingEl = document.getElementById('loadingMessage');
            if (loadingEl) loadingEl.remove();
          }

          async function sendMessage() {
            const message = messageInput.value.trim();
            if (!message || isLoading) return;

            isLoading = true;
            messageInput.value = '';
            addMessage('user', message);
            showLoading();

            try {
              const response = await fetch('http://localhost:5000/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  message,
                  history: state.messages,
                })
              });

              const data = await response.json();
              hideLoading();
              addMessage('ezra', data.response || 'Error: No response');
            } catch (error) {
              hideLoading();
              addMessage('ezra', \`Error: \${error.message}\`);
            } finally {
              isLoading = false;
              messageInput.focus();
            }
          }

          sendBtn.addEventListener('click', sendMessage);
          messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
          });

          messageInput.focus();
        </script>
      </body>
      </html>
    `;
  }

  private async handleMessage(message: any): Promise<void> {
    if (message.command === "sendMessage") {
      this.chatHistory.push({
        role: "user",
        content: message.text,
      });

      // Send to EZRA API
      try {
        const response = await axios.post(this.apiEndpoint, {
          message: message.text,
          history: this.chatHistory,
        });

        const ezraResponse = response.data.response;
        this.chatHistory.push({
          role: "ezra",
          content: ezraResponse,
        });

        if (this.panel) {
          this.panel.webview.postMessage({
            command: "addMessage",
            role: "ezra",
            content: ezraResponse,
          });
        }
      } catch (error) {
        if (this.panel) {
          this.panel.webview.postMessage({
            command: "addMessage",
            role: "ezra",
            content: `Error: ${error}`,
          });
        }
      }
    }
  }

  clearHistory(): void {
    this.chatHistory = [];
    if (this.panel) {
      this.panel.webview.postMessage({ command: "clearChat" });
    }
  }

  revivePanel(webviewPanel: vscode.WebviewPanel, state: any): void {
    this.panel = webviewPanel;
    this.panel.webview.html = this.getWebviewContent();
    this.panel.webview.onDidReceiveMessage(
      (message) => this.handleMessage(message),
      undefined,
      this.context.subscriptions
    );
    this.panel.onDidDispose(() => {
      this.panel = undefined;
    });
  }
}

export function deactivate() {}
