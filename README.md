<p align="center">
  <img src="assets/hero.png" alt="PocketCoder" width="600"/>
</p>

<h1 align="center">📱 PocketCoder</h1>

<p align="center">
  <strong>Code Anywhere. Build Anything. From Your Phone.</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#how-it-works">How It Works</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#contributing">Contributing</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-macOS-blue?style=flat-square" alt="Platform"/>
  <img src="https://img.shields.io/badge/Python-3.9+-green?style=flat-square" alt="Python"/>
  <img src="https://img.shields.io/badge/License-MIT-purple?style=flat-square" alt="License"/>
</p>

---

## 🚀 What is PocketCoder?

**PocketCoder** turns your Telegram into a powerful coding assistant. Chat from your phone, and watch your Mac build complete projects automatically.

No laptop? No problem. Code from a coffee shop, on the train, or from your couch.

<p align="center">
  <img src="assets/cafe.png" alt="Code from anywhere" width="600"/>
</p>

---

<h2 id="features">✨ Features</h2>

<table>
<tr>
<td width="50%">

### 💬 Natural Conversation
Chat naturally - describe what you want, and it gets built. No complex commands needed.

### 🔄 Iterative Development
Start a project, then keep refining. "Add dark mode", "Make it responsive", "Add a login page"...

</td>
<td width="50%">

### 📸 Instant Previews
Get screenshots of your web pages sent right to Telegram. See your work instantly.

### 🎨 Premium UI
Auto-generates modern, beautiful interfaces with animations, gradients, and responsive design.

</td>
</tr>
</table>

---

<h2 id="how-it-works">🛠️ How It Works</h2>

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   📱 You    │────▶│  Telegram   │────▶│  Your Mac   │
│  (Phone)    │     │    Bot      │     │  (Builds)   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                    │
                           ▼                    ▼
                    ┌─────────────┐     ┌─────────────┐
                    │  Response   │◀────│   Files     │
                    │ + Preview   │     │  Created    │
                    └─────────────┘     └─────────────┘
```

1. **💬 Chat** - Message your bot on Telegram
2. **🤔 Plan** - Bot asks clarifying questions
3. **🔨 Build** - Your Mac creates the project
4. **📸 Preview** - Get screenshots instantly
5. **🔄 Iterate** - Keep chatting to refine

---

<h2 id="installation">📦 Installation</h2>

### Prerequisites
- macOS 10.15+
- Python 3.9+
- Telegram account

### Quick Start

```bash
# Clone the repo
git clone https://github.com/MuhammadMehroz786/Pocket-Coder.git
cd Pocket-Coder

# Run setup
./setup.sh
```

### Get Your Bot Token

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow prompts
3. Copy the token to your `.env` file

---

<h2 id="usage">📱 Usage</h2>

### Commands

| Command | Description |
|:--------|:------------|
| `/start` | Welcome & help |
| `/newproject` | Start fresh project |
| `/status` | Current project info |
| `/show` | Get screenshots |
| `/clear` | Clear history |

### Example Conversation

```
You: Create a todo app with dark mode

Bot: Sounds great! A few quick questions:
     - Should it save todos locally or just in memory?
     - Any specific features you need?

You: Local storage, and add due dates

Bot: Perfect! Say "go" when ready to build.

You: go

Bot: 🔨 Building your project...
     📁 todo_app_darkmode
     ✅ Created! Here's a preview:
     [Screenshot]
```

---

<h2 id="example-prompts">💡 Example Prompts</h2>

**Web Apps**
- "Create a portfolio website with animations"
- "Build a dashboard with stat cards"
- "Make a landing page for a startup"

**Utilities**
- "Write a script to organize my downloads"
- "Create a password generator"
- "Build a markdown to HTML converter"

**Games**
- "Make a simple snake game"
- "Create a tic-tac-toe game"

---

## 🖥️ Desktop App

Launch from Applications or run:

```bash
open PocketCoder.app
# or
./run_bot.sh
```

Features:
- Start/Stop bot
- View live logs
- Configure settings
- Manage projects

---

<h2 id="contributing">🤝 Contributing</h2>

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

```bash
# Fork & clone
git checkout -b feature/amazing
git commit -m "Add amazing feature"
git push origin feature/amazing
# Open PR
```

---

## 📄 License

MIT License - see [LICENSE](LICENSE)

---

<p align="center">
  <strong>⭐ Star this repo if you find it useful!</strong>
</p>

<p align="center">
  Made with ❤️ for developers who code on the go
</p>
