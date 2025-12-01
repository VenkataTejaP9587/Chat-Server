import socket
import threading
import os
import json
from cryptography.fernet import Fernet
from datetime import datetime
import hashlib

HOST = '127.0.0.1'
PORT = 5000

# Generate encryption key (share with clients)
key = Fernet.generate_key()
cipher = Fernet(key)

clients = {}
lock = threading.Lock()
typing_users = set()

# Emoji dictionary
emoji_map = {
    ":smile:": "😃",
    ":heart:": "❤️",
    ":party:": "🎉",
    ":sad:": "😢",
    ":thumbs:": "👍",
    ":fire:": "🔥",
    ":rocket:": "🚀",
    ":star:": "⭐",
    ":clap:": "👏",
    ":laugh:": "😂",
}

def timestamp():
    return datetime.now().strftime("[%H:%M:%S]")

def replace_emojis(message):
    for code, emoji in emoji_map.items():
        message = message.replace(code, emoji)
    return message

def log_message(raw_message, username=None, target=None, msg_type="public"):
    with open("chat_history.txt", "a", encoding="utf-8") as f:
        if msg_type == "public":
            f.write(f"{timestamp()} ({username} → Public): {raw_message}\n")
        elif msg_type == "private":
            f.write(f"{timestamp()} ({username} → {target}): {raw_message}\n")
        elif msg_type == "file":
            f.write(f"{timestamp()} ({username} → File): {raw_message}\n")
        elif msg_type == "typing":
            f.write(f"{timestamp()} [Typing] {username} is typing...\n")
        elif msg_type == "system":
            f.write(f"{timestamp()} (System): {raw_message}\n")

def broadcast(message, sender_conn=None, exclude_typing=False):
    with lock:
        for conn in list(clients.keys()):
            if conn != sender_conn:
                try:
                    # Don't send typing indicators to the sender
                    if exclude_typing and "is typing" in message:
                        continue
                    conn.send(cipher.encrypt(message.encode()))
                except:
                    remove_client(conn)

def send_to_user(target_username, message, sender_conn=None):
    with lock:
        for conn, username in clients.items():
            if username == target_username and conn != sender_conn:
                try:
                    conn.send(cipher.encrypt(message.encode()))
                    return True
                except:
                    remove_client(conn)
                    return False
    return False

def remove_client(conn):
    with lock:
        if conn in clients:
            username = clients[conn]
            del clients[conn]
            typing_users.discard(username)
            log_message(f"{username} left the chat", msg_type="system")
            broadcast(f"{timestamp()} [Server] {username} has left the chat.")

def handle_client(conn, addr):
    try:
        conn.send(cipher.encrypt("Enter your username:".encode()))
        username = cipher.decrypt(conn.recv(1024)).decode().strip()

        # Check if username already exists
        with lock:
            if username in clients.values():
                conn.send(cipher.encrypt("Username already taken. Please choose another:".encode()))
                username = cipher.decrypt(conn.recv(1024)).decode().strip()
            clients[conn] = username

        print(f"[NEW CONNECTION] {addr} as {username}")
        log_message(f"{username} joined the chat", msg_type="system")
        broadcast(f"{timestamp()} [Server] {username} has joined the chat.", sender_conn=conn)

        while True:
            try:
                message = cipher.decrypt(conn.recv(4096)).decode()

                if not message:
                    break

                if message == "/typing":
                    with lock:
                        typing_users.add(username)
                    log_message("", username, msg_type="typing")
                    broadcast(f"{timestamp()} [Info] {username} is typing...", sender_conn=conn, exclude_typing=True)
                    continue

                elif message == "/stop_typing":
                    with lock:
                        typing_users.discard(username)
                    continue

                if message.strip().lower() == "/quit":
                    remove_client(conn)
                    conn.close()
                    break

                elif message.strip().lower() == "/users":
                    user_list = ", ".join(clients.values())
                    conn.send(cipher.encrypt(f"{timestamp()} [Server] Online users: {user_list}".encode()))

                elif message.startswith("/msg"):
                    parts = message.split(" ", 2)
                    if len(parts) >= 3:
                        target, msg = parts[1], parts[2]
                        msg = replace_emojis(msg)
                        log_message(msg, username, target, "private")
                        success = send_to_user(target, f"{timestamp()} [Private] {username}: {msg}", conn)
                        if success:
                            conn.send(cipher.encrypt(f"{timestamp()} [Private] You → {target}: {msg}".encode()))
                        else:
                            conn.send(cipher.encrypt(f"{timestamp()} [Error] User '{target}' not found.".encode()))

                elif message.startswith("/file"):
                    # Expect: /file <target_user> <filename> or /file all <filename>
                    parts = message.split(" ", 2)
                    if len(parts) < 3:
                        conn.send(cipher.encrypt(f"{timestamp()} [Error] Usage: /file <username|all> <filename>".encode()))
                        continue
                    
                    target_user, filename = parts[1], parts[2]
                    
                    # Check if file exists
                    if not os.path.exists(filename):
                        conn.send(cipher.encrypt(f"{timestamp()} [Error] File '{filename}' not found.".encode()))
                        continue
                    
                    # Get file size
                    file_size = os.path.getsize(filename)
                    if file_size > 10 * 1024 * 1024:  # 10MB limit
                        conn.send(cipher.encrypt(f"{timestamp()} [Error] File too large. Maximum size: 10MB".encode()))
                        continue
                    
                    # Handle broadcast file sharing (to all users)
                    if target_user.lower() == "all":
                        # Send file info to all users
                        file_info = f"{timestamp()} [File] {username} wants to share '{filename}' ({file_size} bytes) with everyone. Accept? (y/n)"
                        broadcast(file_info, sender_conn=conn)
                        conn.send(cipher.encrypt(f"{timestamp()} [File] File request sent to all users".encode()))
                        log_message(f"File request: {filename} to all users", username, msg_type="file")
                        
                        # Wait for file data
                        try:
                            file_data = cipher.decrypt(conn.recv(file_size + 1000))  # Extra buffer for encryption overhead
                            # Save file with unique name
                            safe_filename = f"{username}_{filename}"
                            with open(f"received_{safe_filename}", "wb") as f:
                                f.write(file_data)
                            
                            # Notify all users
                            broadcast(f"{timestamp()} [File] File '{filename}' received from {username}", sender_conn=conn)
                            conn.send(cipher.encrypt(f"{timestamp()} [File] File '{filename}' shared successfully with all users".encode()))
                            log_message(f"File shared: {filename} to all users", username, msg_type="file")
                            
                        except Exception as e:
                            conn.send(cipher.encrypt(f"{timestamp()} [Error] Failed to share file: {str(e)}".encode()))
                    
                    else:
                        # Handle individual file sharing
                        file_info = f"{timestamp()} [File] {username} wants to send '{filename}' ({file_size} bytes). Accept? (y/n)"
                        success = send_to_user(target_user, file_info, conn)
                        
                        if success:
                            conn.send(cipher.encrypt(f"{timestamp()} [File] File request sent to {target_user}".encode()))
                            log_message(f"File request: {filename} to {target_user}", username, msg_type="file")
                            
                            # Wait for file data
                            try:
                                file_data = cipher.decrypt(conn.recv(file_size + 1000))  # Extra buffer for encryption overhead
                                # Save file with unique name
                                safe_filename = f"{username}_{filename}"
                                with open(f"received_{safe_filename}", "wb") as f:
                                    f.write(file_data)
                                
                                # Notify both users
                                send_to_user(target_user, f"{timestamp()} [File] File '{filename}' received from {username}", conn)
                                conn.send(cipher.encrypt(f"{timestamp()} [File] File '{filename}' sent successfully to {target_user}".encode()))
                                log_message(f"File sent: {filename} to {target_user}", username, msg_type="file")
                                
                            except Exception as e:
                                conn.send(cipher.encrypt(f"{timestamp()} [Error] Failed to send file: {str(e)}".encode()))
                        else:
                            conn.send(cipher.encrypt(f"{timestamp()} [Error] User '{target_user}' not found.".encode()))

                elif message.startswith("/help"):
                    help_text = f"""{timestamp()} [Help] Available commands:
/msg <username> <message> - Send private message
/file <username> <filename> - Send file to specific user
/file all <filename> - Share file with all users
/users - List online users
/help - Show this help
/quit - Leave the chat
Emojis: :smile: :heart: :party: :sad: :thumbs: :fire: :rocket: :star: :clap: :laugh:"""
                    conn.send(cipher.encrypt(help_text.encode()))

                else:
                    # Regular public message
                    message = replace_emojis(message)
                    log_message(message, username, msg_type="public")
                    broadcast(f"{timestamp()} {username}: {message}", sender_conn=conn)

            except Exception as e:
                print(f"Error handling message from {username}: {e}")
                remove_client(conn)
                conn.close()
                break

    except Exception as e:
        print(f"Error in client handler: {e}")
        remove_client(conn)
        conn.close()

def start():
    print(f"[SERVER STARTED] Listening on {HOST}:{PORT}")
    print(f"Secret Key (share with clients): {key.decode()}")
    print("Server features:")
    print("- Private messaging with /msg")
    print("- File sharing with /file")
    print("- Message encryption")
    print("- Typing indicators")
    print("- Emoji support")
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    
    while True:
        try:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
            break
        except Exception as e:
            print(f"Error accepting connection: {e}")

if __name__ == "__main__":
    start()