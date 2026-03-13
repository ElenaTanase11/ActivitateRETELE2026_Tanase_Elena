import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024


class ProductStore:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK"

    def get(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            return f"DATA {self.data[key]}"

    def remove(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            del self.data[key]
        return "OK value deleted"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA"
            items = [f"{k}={v}" for k, v in self.data.items()]
            return "DATA " + ",".join(items)

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
        return "OK all data deleted"

    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            self.data[key] = value
        return "OK Data updated"

    def pop(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            value = self.data.pop(key)
        return f"DATA {value}"


store = ProductStore()


def process_command(command):
    command = command.strip()
    if not command:
        return "ERROR empty command", False

    parts = command.split()
    cmd = parts[0].upper()

    if cmd == "ADD":
        if len(parts) < 3:
            return "ERROR invalid parameters", False
        key = parts[1]
        value = " ".join(parts[2:])
        return store.add(key, value), False

    if cmd == "GET":
        if len(parts) != 2:
            return "ERROR invalid parameters", False
        key = parts[1]
        return store.get(key), False

    if cmd == "REMOVE":
        if len(parts) != 2:
            return "ERROR invalid parameters", False
        key = parts[1]
        return store.remove(key), False

    if cmd == "LIST":
        if len(parts) != 1:
            return "ERROR invalid parameters", False
        return store.list_all(), False

    if cmd == "COUNT":
        if len(parts) != 1:
            return "ERROR invalid parameters", False
        return store.count(), False

    if cmd == "CLEAR":
        if len(parts) != 1:
            return "ERROR invalid parameters", False
        return store.clear(), False

    if cmd == "UPDATE":
        if len(parts) < 3:
            return "ERROR invalid parameters", False
        key = parts[1]
        value = " ".join(parts[2:])
        return store.update(key, value), False

    if cmd == "POP":
        if len(parts) != 2:
            return "ERROR invalid parameters", False
        key = parts[1]
        return store.pop(key), False

    if cmd == "QUIT":
        return "OK bye", True

    return "ERROR unknown command", False


def handle_client(client_socket, addr):
    print(f"[SERVER] Client connected: {addr}")

    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode("utf-8").strip()
                response, should_close = process_command(command)

                client_socket.sendall((response + "\n").encode("utf-8"))

                if should_close:
                    break

            except Exception as e:
                try:
                    client_socket.sendall(f"ERROR server exception: {e}\n".encode("utf-8"))
                except Exception:
                    pass
                break

    print(f"[SERVER] Client disconnected: {addr}")


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, addr),
                daemon=True
            )
            thread.start()


if __name__ == "__main__":
    start_server()