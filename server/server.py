import socket
import threading
import time
from datetime import datetime

class ChatServer:
    def __init__(self, host='0.0.0.0', port=5555):
        self.host = host
        self.port = port
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((self.host, self.port))
        
        self.clients = []
        self.nicknames = []
        self.client_colors = {}
        self.colors = ['\033[92m', '\033[93m', '\033[94m', '\033[95m', '\033[96m']
        self.color_index = 0
        
        print(f"[+] Server started on {self.host}:{self.port}")
        
    def get_timestamp(self):
        return datetime.now().strftime("%H:%M:%S")
    
    def get_color(self, client):
        if client not in self.client_colors:
            self.client_colors[client] = self.colors[self.color_index % len(self.colors)]
            self.color_index += 1
        return self.client_colors[client]
    
    def broadcast(self, message, sender=None):
        """Send message to all clients except sender"""
        for client in self.clients:
            if client != sender:
                try:
                    client.send(message)
                except:
                    
                    self.remove_client(client)
    
    def handle_client(self, client):
        """Handle individual client connections"""
        while True:
            try:
                message = client.recv(1024)
                if not message:
                    break
                
                
                msg_str = message.decode('utf-8')
                
                if msg_str.startswith('/nick '):
                    
                    old_nick = self.nicknames[self.clients.index(client)]
                    new_nick = msg_str[6:].strip()
                    self.nicknames[self.clients.index(client)] = new_nick
                    notification = f"\n[Server] {old_nick} changed name to {new_nick}\n".encode('utf-8')
                    self.broadcast(notification)
                    client.send(f"[Server] You are now known as {new_nick}\n".encode('utf-8'))
                    continue
                
                elif msg_str == '/online':
                    
                    online_list = "\n=== Online Users ===\n"
                    for i, nick in enumerate(self.nicknames):
                        status = "🟢"
                        online_list += f"{status} {nick}\n"
                    online_list += "===================\n"
                    client.send(online_list.encode('utf-8'))
                    continue
                
                elif msg_str == '/quit' or msg_str == '/exit':
                    break
                
                elif msg_str.startswith('/pm '):
                    
                    parts = msg_str[4:].split(' ', 1)
                    if len(parts) == 2:
                        target_user, pm_message = parts
                        if target_user in self.nicknames:
                            target_index = self.nicknames.index(target_user)
                            pm_header = f"\n[PM from {self.nicknames[self.clients.index(client)]}]: {pm_message}\n"
                            self.clients[target_index].send(pm_header.encode('utf-8'))
                            client.send(f"[PM to {target_user}]: {pm_message}\n".encode('utf-8'))
                        else:
                            client.send(f"[Server] User '{target_user}' not found\n".encode('utf-8'))
                    continue
                
                
                sender_index = self.clients.index(client)
                nickname = self.nicknames[sender_index]
                timestamp = self.get_timestamp()
                formatted_msg = f"\n{self.get_color(client)}[{timestamp}] {nickname}: \033[0m{msg_str}"
                print(f"[{timestamp}] {nickname}: {msg_str}")
                self.broadcast(formatted_msg.encode('utf-8'), sender=client)
                
            except:
                break
        
        self.remove_client(client)
    
    def remove_client(self, client):
        """Remove a client and broadcast leave message"""
        if client in self.clients:
            index = self.clients.index(client)
            nickname = self.nicknames[index]
            
            self.clients.remove(client)
            self.nicknames.pop(index)
            
            leave_msg = f"\n[Server] {nickname} left the chat\n".encode('utf-8')
            self.broadcast(leave_msg)
            print(f"[-] {nickname} disconnected")
            
            client.close()
    
    def accept_connections(self):
        """Accept new client connections"""
        self.server.listen()
        print("[+] Waiting for connections...\n")
        
        while True:
            try:
                client, address = self.server.accept()
                print(f"[+] New connection from {address}")
                
                
                client.send("NICK".encode('utf-8'))
                nickname = client.recv(1024).decode('utf-8')
                
                
                if nickname in self.nicknames:
                    client.send("NICK_EXISTS".encode('utf-8'))
                    client.close()
                    continue
                
                self.nicknames.append(nickname)
                self.clients.append(client)
                
                
                welcome = f"\n[Server] Welcome {nickname}! Type /help for commands\n"
                client.send(welcome.encode('utf-8'))
                
                
                join_msg = f"\n[Server] {nickname} joined the chat!\n".encode('utf-8')
                self.broadcast(join_msg, sender=client)
                
                
                online_msg = "\n=== Online Users ===\n"
                for nick in self.nicknames:
                    online_msg += f"🟢 {nick}\n"
                online_msg += "===================\n"
                client.send(online_msg.encode('utf-8'))
                
                
                thread = threading.Thread(target=self.handle_client, args=(client,))
                thread.daemon = True
                thread.start()
                
            except KeyboardInterrupt:
                print("\n[!] Server shutting down...")
                break
    
    def run(self):
        """Start the chat server"""
        try:
            self.accept_connections()
        finally:
            for client in self.clients:
                client.close()
            self.server.close()
            print("[!] Server closed")

if __name__ == "__main__":
    
    server_ip = input("Enter server IP (press Enter for 0.0.0.0): ") or '0.0.0.0'
    server_port = int(input("Enter port (press Enter for 5555): ") or 5555)
    
    print(f"\n=== WhatsApp-like Chat Server ===\n")
    print(f"Server will run on: {server_ip}:{server_port}")
    print("Commands available to clients:")
    print("  /help           - Show commands")
    print("  /nick <name>    - Change nickname")
    print("  /online         - Show online users")
    print("  /pm <user> <msg>- Send private message")
    print("  /quit or /exit  - Leave chat")
    print("  Ctrl+C          - Shutdown server\n")
    
    server = ChatServer(host=server_ip, port=server_port)
    server.run()