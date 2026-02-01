# 💀 HADALWARE CHARON - The Ferryman

A high-end Windows mining launcher for Neptune Privacy ($XNT) that wraps the Igotek Linux miner via WSL.

## 🌟 Features

- **Cross-Platform Development**: Runs in mock mode on macOS for development, real mode on Windows with WSL
- **Cyberpunk GUI**: Dark, modern interface built with CustomTkinter
- **DevFee System**: Automatic 58min/2min wallet rotation (2% dev fee)
- **WSL Integration**: Seamless execution of Linux mining binaries on Windows
- **Auto-Configuration**: Automatic HugePages setup for optimal performance
- **Smooth UX**: Displays "Recalibrating Flow..." during wallet switches (no jarring "Stopped" messages)

## 📋 Requirements

### For Windows (Production)
- Windows 10/11
- WSL2 installed and configured
- Python 3.11+

### For macOS (Development)
- macOS (any version)
- Python 3.11+
- App runs in mock mode (simulates mining for testing GUI/logic)

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd CHARON

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
python main.py
```

**On macOS**: The application runs in mock mode. You'll see `[MOCK]` prefixes in the console and simulated hashrate output.

**On Windows**: The application connects to WSL and runs the real Igotek miner.

### Configuration

1. Enter your Neptune Privacy wallet address (multi-line textbox supports the full 1024-character address)
2. Set a worker name (default: `charon-rig`)
3. Select pool (default: DrPool - `stratum+tcp://xnt.drpool.io:30120`)
4. Click **⚡ START MINING**

## ⚙️ How It Works

### DevFee Cycle
The miner operates on a 60-minute cycle:
- **58 minutes**: Mining to YOUR wallet
- **2 minutes**: Mining to DevFee wallet (2% fee)

The miner process is gracefully restarted during wallet switches with a status message: "🔄 Recalibrating Flow..."

### Architecture

- **PlatformManager**: Detects OS and provides mock/real execution modes
- **CharonMiner**: Manages mining process, DevFee rotation, and wallet switching
- **CharonGUI**: CustomTkinter-based interface with real-time console output
- **Mock Mode**: For macOS development, simulates all WSL commands and mining output

## 🏗️ Building Windows Executable

The repository includes a GitHub Actions workflow that automatically builds a Windows `.exe` on every push to `main`.

### Manual Build (Windows)

```bash
pyinstaller --onefile --windowed --name Charon --add-data "coins.json;." main.py
```

The executable will be in `dist/Charon.exe`

## 📁 Project Structure

```
CHARON/
├── main.py                 # Main application
├── coins.json              # Coin configuration (Igotek miner settings)
├── requirements.txt        # Python dependencies
├── .github/
│   └── workflows/
│       └── build.yml       # CI/CD pipeline for Windows builds
└── README.md              # This file
```

## 🔧 Configuration (coins.json)

```json
{
  "XNT": {
    "name": "Neptune Privacy ($XNT)",
    "engine_type": "binary_linux",
    "download_url": "https://github.com/gokyuzugokturk/igotek-xnt-miner/releases/download/v2.0.0/igotek-xnt-linux.tar.gz",
    "executable": "igotek-miner",
    "chmod_needed": true,
    "setup_cmd": "sudo sysctl -w vm.nr_hugepages=3072",
    "launch_cmd_template": "./igotek-miner --pool {pool} --wallet {wallet} --worker {worker}",
    "default_pool": "stratum+tcp://xnt.drpool.io:30120",
    "info_link": "https://github.com/gokyuzugokturk/igotek-xnt-miner"
  }
}
```

## 🛠️ Development

### Testing on macOS

The application automatically detects macOS and runs in mock mode:
- All WSL commands are logged with `[MOCK]` prefix
- Mining output is simulated with realistic hashrate values
- DevFee cycle timing can be shortened for testing (edit `USER_WALLET_TIME` and `DEV_WALLET_TIME` constants)

### Debugging

Console output is displayed in real-time in the GUI. All subprocess commands and miner output are logged.

## 📝 License

This software includes a 2% DevFee to support development. The DevFee wallet is hardcoded and operates transparently via the 58/2 minute rotation.

## 🔗 Resources

- Neptune Privacy: https://www.neptuneprivacy.com/
- Igotek Miner: https://github.com/gokyuzugokturk/igotek-xnt-miner
- DrPool: https://drpool.io/

---

**⛧ Cross the river. Pay the ferryman. ⛧**
