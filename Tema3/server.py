import socket
import json
import os
import threading
from datetime import datetime

# Configuration
SERVER_HOST = 'localhost'
SERVER_PORT = 5000
FILES_DIR = 'files'
DEFAULT_USER = 'student'
DEFAULT_PASSWORD = '1234'

file_history = {}  # filename -> list of operation strings

def log_operation(filename, operation):
    if filename not in file_history:
        file_history[filename] = []
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    file_history[filename].append(f'[{timestamp}] {operation}')

def ensure_files_dir():
    if not os.path.exists(FILES_DIR):
        os.makedirs(FILES_DIR)
        print(f"Directory '{FILES_DIR}' created")

def authenticate(username, password):
    return username == DEFAULT_USER and password == DEFAULT_PASSWORD

def handle_client(conn, addr):
    print(f"\nClient connected from {addr}")
    authenticated = False

    try:
        while True:
            request_data = conn.recv(4096).decode('utf-8')
            if not request_data:
                break

            try:
                request = json.loads(request_data)
                command = request.get('command')
                print(f"Command received: {command}")

                if command == 'login':
                    username = request.get('username')
                    password = request.get('password')
                    if authenticate(username, password):
                        authenticated = True
                        response = {'status': 'success', 'message': f'Welcome {username}!'}
                        print(f"User {username} authenticated")
                    else:
                        response = {'status': 'error', 'message': 'Invalid credentials'}

                elif not authenticated:
                    response = {'status': 'error', 'message': 'Not authenticated. Use login first'}

                elif command == 'create_file':
                    filename = request.get('filename')
                    content = request.get('content', '')
                    filepath = os.path.join(FILES_DIR, filename)
                    with open(filepath, 'w') as f:
                        f.write(content)
                    response = {'status': 'success', 'message': f'File {filename} created on server'}
                    print(f"File created: {filename}")

                elif command == 'upload':
                    filename = request.get('filename')
                    content = request.get('content')
                    filepath = os.path.join(FILES_DIR, filename)
                    with open(filepath, 'w') as f:
                        f.write(content)
                    response = {'status': 'success', 'message': f'File {filename} uploaded'}
                    print(f"File uploaded: {filename}")

                elif command == 'rename_file':
                    old_name = request.get('old_name')
                    new_name = request.get('new_name')
                    old_path = os.path.join(FILES_DIR, old_name)
                    new_path = os.path.join(FILES_DIR, new_name)
                    if not os.path.exists(old_path):
                        response = {'status': 'error', 'message': f'File {old_name} not found'}
                    elif os.path.exists(new_path):
                        response = {'status': 'error', 'message': f'File {new_name} already exists'}
                    else:
                        os.rename(old_path, new_path)
                        log_operation(new_name, f'renamed from {old_name}')
                        response = {'status': 'success', 'message': f'File renamed: {old_name} -> {new_name}'}
                        print(f'File renamed: {old_name} -> {new_name}')

                elif command == 'read_file':
                    filename = request.get('filename')
                    filepath = os.path.join(FILES_DIR, filename)
                    if not os.path.exists(filepath):
                        response = {'status': 'error', 'message': f'File {filename} not found'}
                    else:
                        with open(filepath, 'r') as f:
                            content = f.read()
                        log_operation(filename, 'read')
                        response = {'status': 'success', 'content': content}
                        print(f'File read: {filename}')

                elif command == 'download':
                    filename = request.get('filename')
                    filepath = os.path.join(FILES_DIR, filename)
                    if not os.path.exists(filepath):
                        response = {'status': 'error', 'message': f'File {filename} not found'}
                    else:
                        with open(filepath, 'r') as f:
                            content = f.read()
                        log_operation(filename, 'downloaded')
                        response = {'status': 'success', 'content': content, 'filename': filename}
                        print(f'File downloaded: {filename}')

                elif command == 'edit_file':
                    filename = request.get('filename')
                    content = request.get('content', '')
                    filepath = os.path.join(FILES_DIR, filename)
                    if not os.path.exists(filepath):
                        response = {'status': 'error', 'message': f'File {filename} not found'}
                    else:
                        with open(filepath, 'w') as f:
                            f.write(content)
                        log_operation(filename, 'edited')
                        response = {'status': 'success', 'message': f'File {filename} updated'}
                        print(f'File edited: {filename}')

                elif command == 'see_file_operation_history':
                    filename = request.get('filename')
                    history = file_history.get(filename, [])
                    response = {'status': 'success', 'history': history}
                    print(f'History requested for: {filename}')

                elif command == 'list_files':
                    files = os.listdir(FILES_DIR)
                    response = {'status': 'success', 'files': files}
                    print(f"Files listed: {len(files)} files found")

                elif command == 'logout':
                    authenticated = False
                    response = {'status': 'success', 'message': 'Logged out'}
                    print("User logged out")

                else:
                    response = {'status': 'error', 'message': f'Unknown command: {command}'}

            except Exception as e:
                response = {'status': 'error', 'message': str(e)}
                print(f"Error: {str(e)}")

            conn.send(json.dumps(response).encode('utf-8'))

    except Exception as e:
        print(f"Connection error: {str(e)}")
    finally:
        conn.close()
        print(f"Client disconnected from {addr}")


def start_server():
    ensure_files_dir()

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((SERVER_HOST, SERVER_PORT))
    server_socket.listen(5)

    print("=" * 60)
    print("FTP SERVER STARTED")
    print("=" * 60)
    print(f"Host: {SERVER_HOST}")
    print(f"Port: {SERVER_PORT}")
    print(f"Files Directory: {FILES_DIR}")
    print(f"Default User: {DEFAULT_USER}")
    print(f"Default Password: {DEFAULT_PASSWORD}")
    print("=" * 60)

    try:
        while True:
            conn, addr = server_socket.accept()
            client_thread = threading.Thread(target=handle_client, args=(conn, addr))
            client_thread.daemon = True
            client_thread.start()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    finally:
        server_socket.close()


if __name__ == '__main__':
    start_server()
