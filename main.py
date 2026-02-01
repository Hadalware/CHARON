#!/usr/bin/env python3
"""
Hadalware Charon - The Ferryman
A cross-platform Neptune Privacy (XNT) mining launcher
"""

import os
import sys
import json
import platform
import subprocess
import threading
import time
import random
from pathlib import Path
from typing import Optional, Dict
import requests
import tarfile
import customtkinter as ctk

# ========== DEV WALLET ==========
DEV_WALLET = """nolgam1u6pgavhw2qj3em0w4muwf5u4n7qjanqn64x4l08h8sjkxmdhz7t3zpdh6gj9nmkz59ve6wupwfve9hky3vvuuqvva6xec3fm5rxfhcw7xmxam4dertnud965w37w29v98rxmk7ttr9eh5640hmnw3j7cd8vxq2wdtvxhwl5jxnf94mqx4gknsyp84cz72z34effq2x23c4dfz3xxv4vjs2kp3zpsjewjzgqvp4svlset37jgauddu7tvjl6ree0aaezg3wc96amc7683ak48zeazq228ele8karnaqfweeppakz5jehwnt6jtg04vjjy8d2ynafmg7lcjvc6ehd7gdljnxgwfkq9y9qvmhcddvge7y8e6r3q9d27c6wwqlwyeu964al38hn7fhuum8apv0etycnkccjzehw6zs2xuzamznc672qp2jvcyklqpmprpxgmxrvzyf4eqmsj27tdpshyhy5drefur2mduw859pc0488t34uyl4qpkr5z542532emdn9jk4yy5pu9g3z045r0yejdcqqnnxgnq6ytf0swstd7sr4hnd9e4rkdq6rtql52a06xjaq382lh6ms8fkj5yjf2f5ppuw9fqfs8ygpz9yyx50ndkt62f0nxrm6jt8jxskdjd9w7hdd93u7dul469sh4w9xmdyhe7dlfjvthszcvwz3mhltg0g64zlnu56lqk7e63p84lpuwn2s4rlzxftz7wrcfc8rf6ge00fnetrpn62wlu2czh8v88gf0afyhw49vxs22wx5djc0fnpnk7s0z5t83kvcy5dk76ufqaylv5pq6k6uc3kts96mc6f9mrpld7gzy92ahaapgxte93lpdsfauvtf4we0yec084q2fddhepfe4kv3smutldwgrmr47m9wtkj8zwegra9p3npw2xntjd093tlrpgcqhuphyqm6zp7xh8q99wdrghc900l0jdlmdd2va6a2z5lkn8erhyfrtyyvljzz4n7lq9gt42dr3hxj4ap8hgz3p47m6msg86uf4qlw96u3lnukt3x65qj7lc6errq27vu4rrnrgsw0vx02veaj0raexttcpxhlaytgp09gjq3rpvs32q5ds4he3urjf9g2m4k9f8tpygzv89f4ct6lhhtzayt9n48d5uq2t6uhg0j8zkuevmdq792a9su3mh24xk3fau5vma2jl7xmjwn6dpdzahpj3uvwzus34ne4ess6pf7juswlx6wx3tj7v6999420x56p8ewsdc6m3vc63qr8jhugr0n892wc09jqqh9sx2aj9nderua8m8n33n2ak7emj4084j62634j8cg2en4q470mkymmpd9cz9rwnuncwzehkm7z2aqw6e69qf0gz0rpwe3vlsqkwprmmg6qfqd9nw0gj7ptpufuxl2etxs6skq7jjvtez84tauc2exfx9rvht7ceqvjaqjp5wdywk3crkau5rurftjuct7n3f"""


class PlatformManager:
    """Manages platform-specific operations (WSL on Windows, Mock on macOS)"""
    
    def __init__(self, log_callback):
        self.is_windows = platform.system() == 'Windows'
        self.log = log_callback
        
    def execute_wsl_command(self, command: str, cwd: Optional[str] = None) -> subprocess.Popen:
        """Execute a command via WSL (Windows) or mock it (macOS)"""
        if self.is_windows:
            # Real WSL execution
            full_cmd = ['wsl', 'bash', '-c', command]
            return subprocess.Popen(
                full_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=cwd
            )
        else:
            # Mock mode for macOS
            self.log(f"[MOCK] WSL Command: {command}\n")
            return MockProcess(self.log)
    
    def check_wsl_available(self) -> bool:
        """Check if WSL is available (always True in mock mode)"""
        if self.is_windows:
            try:
                result = subprocess.run(['wsl', 'echo', 'test'], 
                                       capture_output=True, timeout=5)
                return result.returncode == 0
            except Exception as e:
                self.log(f"❌ WSL not available: {e}\n")
                return False
        else:
            self.log("[MOCK] WSL check: OK\n")
            return True


class MockProcess:
    """Mock process for macOS development"""
    
    def __init__(self, log_callback):
        self.log = log_callback
        self.returncode = None
        self._running = True
        self._thread = threading.Thread(target=self._simulate_output, daemon=True)
        self._thread.start()
    
    def _simulate_output(self):
        """Simulate mining output"""
        hashrates = [125.5, 126.3, 124.8, 127.1, 125.9, 126.7]
        time.sleep(2)
        self.log("[MOCK] Miner starting...\n")
        time.sleep(1)
        self.log("[MOCK] Connected to pool\n")
        
        while self._running:
            hr = random.choice(hashrates)
            self.log(f"[MOCK] Hashrate: {hr:.1f} MH/s | Shares: {random.randint(10, 50)}\n")
            time.sleep(3)
    
    def poll(self):
        """Check if process is still running"""
        return None if self._running else 0
    
    def terminate(self):
        """Stop the mock process"""
        self._running = False
        self.returncode = 0
    
    def kill(self):
        """Force stop the mock process"""
        self.terminate()


class CharonMiner:
    """Main mining logic with DevFee rotation"""
    
    # DevFee cycle times (in seconds)
    USER_WALLET_TIME = 58 * 60  # 58 minutes
    DEV_WALLET_TIME = 2 * 60    # 2 minutes
    
    def __init__(self, platform_mgr: PlatformManager, config: Dict):
        self.platform = platform_mgr
        self.config = config
        self.process: Optional[subprocess.Popen] = None
        self.is_mining = False
        self.current_wallet = None
        self.cycle_thread = None
        self.miner_dir = Path.home() / '.charon' / 'miner'
        
    def setup_miner(self, log_callback) -> bool:
        """Download and setup the miner binary"""
        self.miner_dir.mkdir(parents=True, exist_ok=True)
        
        executable_path = self.miner_dir / self.config['executable']
        
        if executable_path.exists():
            log_callback("✅ Miner already downloaded\n")
            return True
        
        log_callback(f"📥 Downloading miner from {self.config['download_url']}...\n")
        
        if not self.platform.is_windows:
            log_callback("[MOCK] Download skipped in mock mode\n")
            return True
        
        try:
            response = requests.get(self.config['download_url'], stream=True, timeout=30)
            response.raise_for_status()
            
            tar_path = self.miner_dir / 'miner.tar.gz'
            with open(tar_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            log_callback("📦 Extracting...\n")
            with tarfile.open(tar_path, 'r:gz') as tar:
                tar.extractall(self.miner_dir)
            
            tar_path.unlink()
            log_callback("✅ Miner ready\n")
            return True
            
        except Exception as e:
            log_callback(f"❌ Setup failed: {e}\n")
            return False
    
    def configure_hugepages(self, log_callback) -> bool:
        """Configure HugePages in WSL"""
        log_callback("🔧 Configuring HugePages...\n")
        
        if not self.platform.is_windows:
            log_callback("[MOCK] HugePages configured\n")
            return True
        
        try:
            cmd = self.config['setup_cmd']
            process = self.platform.execute_wsl_command(cmd)
            process.wait(timeout=10)
            log_callback("✅ HugePages configured\n")
            return True
        except Exception as e:
            log_callback(f"⚠️ HugePages setup warning: {e}\n")
            return True  # Non-critical, continue anyway
    
    def start_mining(self, wallet: str, pool: str, worker: str, log_callback):
        """Start the mining process"""
        self.is_mining = True
        self.current_wallet = wallet
        
        # Start the DevFee cycle
        self.cycle_thread = threading.Thread(
            target=self._devfee_cycle,
            args=(wallet, pool, worker, log_callback),
            daemon=True
        )
        self.cycle_thread.start()
    
    def _devfee_cycle(self, user_wallet: str, pool: str, worker: str, log_callback):
        """Manages the 58min/2min DevFee wallet rotation"""
        while self.is_mining:
            # Mine to user wallet
            log_callback("\n💎 Mining to YOUR wallet...\n")
            self._start_miner_process(user_wallet, pool, worker, log_callback)
            
            # Wait for user wallet period
            self._wait_interruptible(self.USER_WALLET_TIME)
            if not self.is_mining:
                break
            
            # Switch to DevFee wallet
            log_callback("\n🔄 Recalibrating Flow...\n")
            self._stop_miner_process()
            time.sleep(2)
            
            log_callback("⚡ Mining to DevFee (2 min)...\n")
            self._start_miner_process(DEV_WALLET, pool, f"{worker}_dev", log_callback)
            
            # Wait for dev fee period
            self._wait_interruptible(self.DEV_WALLET_TIME)
            if not self.is_mining:
                break
            
            # Switch back to user wallet
            log_callback("\n🔄 Recalibrating Flow...\n")
            self._stop_miner_process()
            time.sleep(2)
    
    def _start_miner_process(self, wallet: str, pool: str, worker: str, log_callback):
        """Start the miner subprocess"""
        # Build command
        launch_cmd = self.config['launch_cmd_template'].format(
            pool=pool,
            wallet=wallet.strip().replace('\n', ''),
            worker=worker
        )
        
        # Change to miner directory for WSL
        if self.platform.is_windows:
            wsl_miner_path = f"/home/$USER/.charon/miner"
            full_cmd = f"cd {wsl_miner_path} && {launch_cmd}"
        else:
            full_cmd = launch_cmd
        
        self.process = self.platform.execute_wsl_command(full_cmd)
        
        # Stream output
        threading.Thread(
            target=self._stream_output,
            args=(log_callback,),
            daemon=True
        ).start()
    
    def _stream_output(self, log_callback):
        """Stream miner output to GUI"""
        if not self.process:
            return
        
        # MockProcess handles its own output
        if isinstance(self.process, MockProcess):
            return
        
        try:
            for line in self.process.stdout:
                if line:
                    log_callback(line)
        except Exception as e:
            log_callback(f"Output stream error: {e}\n")
    
    def _stop_miner_process(self):
        """Stop the current miner process"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except:
                self.process.kill()
            self.process = None
    
    def _wait_interruptible(self, seconds: int):
        """Wait for a duration, but check is_mining flag frequently"""
        end_time = time.time() + seconds
        while time.time() < end_time and self.is_mining:
            time.sleep(1)
    
    def stop_mining(self):
        """Stop all mining"""
        self.is_mining = False
        self._stop_miner_process()


class CharonGUI:
    """Customtkinter GUI with cyberpunk theme"""
    
    def __init__(self):
        # Load config
        with open('coins.json', 'r') as f:
            self.coins_config = json.load(f)
        
        self.config = self.coins_config['XNT']
        
        # Setup window
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        self.root = ctk.CTk()
        self.root.title("💀 HADALWARE CHARON - The Ferryman")
        self.root.geometry("900x700")
        
        # Platform manager
        self.platform = PlatformManager(self.log)
        self.miner = CharonMiner(self.platform, self.config)
        
        self._build_ui()
        
    def _build_ui(self):
        """Build the GUI interface"""
        # Header
        header = ctk.CTkLabel(
            self.root,
            text="⛧ CHARON ⛧\nTHE FERRYMAN",
            font=("Courier New", 28, "bold"),
            text_color="#00ffff"
        )
        header.pack(pady=20)
        
        # Config frame
        config_frame = ctk.CTkFrame(self.root)
        config_frame.pack(padx=20, pady=10, fill="x")
        
        # Wallet input (multi-line!)
        ctk.CTkLabel(config_frame, text="Neptune Wallet Address:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(10,5))
        
        self.wallet_input = ctk.CTkTextbox(config_frame, height=100, font=("Courier New", 9))
        self.wallet_input.pack(padx=10, pady=5, fill="x")
        
        # Worker name
        ctk.CTkLabel(config_frame, text="Worker Name:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(10,5))
        self.worker_input = ctk.CTkEntry(config_frame, placeholder_text="rig-001")
        self.worker_input.pack(padx=10, pady=5, fill="x")
        self.worker_input.insert(0, "charon-rig")
        
        # Pool
        ctk.CTkLabel(config_frame, text="Pool:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=(10,5))
        self.pool_input = ctk.CTkEntry(config_frame)
        self.pool_input.pack(padx=10, pady=5, fill="x")
        self.pool_input.insert(0, self.config['default_pool'])
        
        # Control buttons
        btn_frame = ctk.CTkFrame(self.root)
        btn_frame.pack(pady=20)
        
        self.start_btn = ctk.CTkButton(
            btn_frame,
            text="⚡ START MINING",
            command=self.start_mining,
            font=("Arial", 14, "bold"),
            fg_color="#00ff00",
            text_color="#000000",
            hover_color="#00cc00",
            width=200,
            height=40
        )
        self.start_btn.pack(side="left", padx=10)
        
        self.stop_btn = ctk.CTkButton(
            btn_frame,
            text="⛔ STOP",
            command=self.stop_mining,
            font=("Arial", 14, "bold"),
            fg_color="#ff0000",
            hover_color="#cc0000",
            width=200,
            height=40,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=10)
        
        # Status
        self.status_label = ctk.CTkLabel(
            self.root,
            text="Status: Idle",
            font=("Arial", 12, "bold"),
            text_color="#ffff00"
        )
        self.status_label.pack(pady=10)
        
        # Console output
        ctk.CTkLabel(self.root, text="Console Output:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", padx=20)
        
        self.console = ctk.CTkTextbox(
            self.root,
            font=("Courier New", 10),
            text_color="#00ff00",
            fg_color="#0a0a0a"
        )
        self.console.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Footer
        footer = ctk.CTkLabel(
            self.root,
            text=f"Neptune Privacy ($XNT) | DrPool | 2% DevFee | {'[MOCK MODE - macOS]' if not self.platform.is_windows else 'WSL Mode'}",
            font=("Arial", 9),
            text_color="#888888"
        )
        footer.pack(pady=10)
    
    def log(self, message: str):
        """Append to console"""
        self.console.insert("end", message)
        self.console.see("end")
    
    def start_mining(self):
        """Start mining button handler"""
        wallet = self.wallet_input.get("1.0", "end").strip()
        worker = self.worker_input.get().strip()
        pool = self.pool_input.get().strip()
        
        if not wallet:
            self.log("❌ Please enter a wallet address\n")
            return
        
        if not worker:
            worker = "charon-rig"
        
        self.log("\n" + "="*50 + "\n")
        self.log("🚀 Initializing Charon...\n")
        
        # Check WSL
        if not self.platform.check_wsl_available():
            self.log("❌ WSL not available. Install WSL2 on Windows.\n")
            return
        
        # Setup miner
        if not self.miner.setup_miner(self.log):
            return
        
        # Configure HugePages
        self.miner.configure_hugepages(self.log)
        
        # Update UI
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="Status: ⚡ MINING", text_color="#00ff00")
        
        # Start mining
        self.miner.start_mining(wallet, pool, worker, self.log)
    
    def stop_mining(self):
        """Stop mining button handler"""
        self.log("\n🛑 Stopping mining...\n")
        self.miner.stop_mining()
        
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status_label.configure(text="Status: Stopped", text_color="#ff0000")
        self.log("✅ Mining stopped\n")
    
    def run(self):
        """Start the GUI"""
        self.root.mainloop()


if __name__ == "__main__":
    app = CharonGUI()
    app.run()
