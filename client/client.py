# chat_client.py
import socket
import threading
import sys
import os
from datetime import datetime
import time 

class ChatClient:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.running = True
        self.nickname = ""
        
    def clear_screen(self):
        """Clear console screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_banner(self):
        """Print chat banner"""
        banner = """
        ╔═══════════════════════════════════════╗
        ║      WhatsApp-like Chat Client        ║
        ╚═══════════════════════════════════════╝
        """
        print(banner)
    
    def print_help(self):
        """Print help menu"""
        help_text = """
        ╔═══════════════════════════════════════╗
        ║            CHAT COMMANDS              ║
        ╠═══════════════════════════════════════╣
        ║ /help           - Show this help      ║
        ║ /nick <name>    - Change nickname     ║
        ║ /online         - Show online users   ║
        ║ /pm <user> <msg>- Private message     ║
        ║ /quit or /exit  - Leave chat          ║
        ║ Ctrl+C          - Exit program        ║
        ╚═══════════════════════════════════════╝
        """
        print(help_text)
    
    def receive_messages(self):
        """Thread function to receive messages"""
        while self.running:
            try:
                message = self.client.recv(1024).decode('utf-8')
                if message == "NICK":
                    self.client.send(self.nickname.encode('utf-8'))
                elif message == "NICK_EXISTS":
                    print("\n[!] Nickname already taken! Please restart with different name.")
                    self.running = False
                    break
                elif message:
                    print(message, end='')
                    sys.stdout.flush()
            except:
                print("\n[!] Connection lost!")
                self.running = False
                break
    
    def send_messages(self):
        """Thread function to send messages"""
        while self.running:
            try:
                message = input()
                
                if not self.running:
                    break
                    
                if message.lower() in ['/quit', '/exit']:
                    self.client.send(message.encode('utf-8'))
                    self.running = False
                    print("\n[!] Leaving chat...")
                    break
                elif message.lower() == '/help':
                    self.print_help()
                    continue
                elif message.strip():
                    self.client.send(message.encode('utf-8'))
                    
            except KeyboardInterrupt:
                print("\n[!] Disconnecting...")
                self.client.send("/quit".encode('utf-8'))
                self.running = False
                break
            except:
                break
    
    def connect(self, server_ip, server_port, nickname):
        """Connect to chat server"""
        self.nickname = nickname
        
        try:
            self.client.connect((server_ip, server_port))
            print(f"[+] Connected to {server_ip}:{server_port}")
            
            # Start receive thread
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            # Start send thread
            send_thread = threading.Thread(target=self.send_messages)
            send_thread.daemon = True
            send_thread.start()
            
            # Keep main thread alive
            while self.running:
                time.sleep(0.1)
                
        except ConnectionRefusedError:
            print(f"[!] Could not connect to {server_ip}:{server_port}")
            print("[!] Make sure server is running")
        except Exception as e:
            print(f"[!] Connection error: {e}")
        finally:
            self.client.close()
            print("[!] Connection closed")

if __name__ == "__main__":
    client = ChatClient()
    client.clear_screen()
    client.print_banner()
    
    print("\n" + "═" * 50)
    
    # Get connection details
    default_ip = "192.168.18.40"  # Change to your Kali VM IP
    server_ip = input(f"Enter server IP [default: {default_ip}]: ") or default_ip
    server_port = int(input("Enter port [default: 5555]: ") or 5555)
    
    # Get nickname
    while True:
        nickname = input("Enter your nickname: ").strip()
        if nickname:
            break
        print("[!] Nickname cannot be empty!")
    
    client.clear_screen()
    client.print_banner()
    print(f"\n[+] Connecting as '{nickname}' to {server_ip}:{server_port}")
    print("[+] Type /help for commands")
    print("[+] Type /quit to exit\n")
    print("═" * 50 + "\n")
    
    # Connect to server
    client.connect(server_ip, server_port, nickname)